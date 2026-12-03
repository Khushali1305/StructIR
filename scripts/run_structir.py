"""StructIR ablations A0-A4 (plus B0/B2 references) on the official FollowIR rerank pools, with paired bootstrap CIs.

Follows docs/evaluation_protocol.md (frozen before the first real run). CPU only by default:

  python scripts/run_structir.py --raw data/raw --parser p0plus --evidence e0 --tag p0plus_e0
  python scripts/run_structir.py --raw data/raw --parser p0     --evidence e0 --tag p0_e0

GPU-produced inputs (see scripts/gpu/README.md) plug in without code changes:
  --parser file --structure data/intermediate/structure_P1.jsonl       (records: pair_id "task/qid", variant og|changed, need)
  --evidence file --evidence-file data/intermediate/evidence_E2.jsonl  (rows: pair_id, doc_id, labels {atom quote: true|false|unknown})
  --dump-structure PATH writes the structures this run used, in the same format, so a GPU judge can label exactly those atoms.

Methods (same pool, both variants scored independently):
  B0  official BM25, query only                 (== FollowIR BM25 without instruction; p-MRR is 0 by construction)
  B2  official BM25, query + instruction         (== the FollowIR BM25 reranker; reproduces paper Table 2)
  A0  topic only (topical = B0 scores)           A1 +MUST   A2 +MUST_NOT   A3 +MUST+MUST_NOT   A4 +conditional (full)
Scorer: reranking/transparent.py with weights fixed at 1 and UNKNOWN = 0 (protocol §6; NOT tuned on these data).
If a structure fails validation for a variant, that variant falls back to B2 (README §6.5) and errors.log records it.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
PRIMARY = {"robust04": "ap_og", "core17": "ap_og", "news21": "ndcg5_og"}
PRIMARY_CQ = {"robust04": "ap_og_on_changed_qrels", "core17": "ap_og_on_changed_qrels", "news21": "ndcg5_og_on_changed_qrels"}
METRIC_NAME = {"robust04": "MAP", "core17": "MAP", "news21": "nDCG@5"}
A_METHODS = {"A0_topic": "topic", "A1_topic_must": "topic+must", "A2_topic_must_not": "topic+must_not",
             "A3_topic_must_must_not": "topic+must+must_not", "A4_full": "full"}
ALL_METHODS = ["B0_bm25_query", "B2_bm25_query_plus_instruction"] + list(A_METHODS)
COMPARISONS = [("C1", "A4_full", "B2_bm25_query_plus_instruction"), ("C2", "A4_full", "A0_topic"),
               ("C3a", "A1_topic_must", "A0_topic"), ("C3b", "A2_topic_must_not", "A0_topic"),
               ("C3c", "A3_topic_must_must_not", "A0_topic")]


def bm25_three(bm, query: str, ins_og: str, ins_ch: str, passages: list[str]):
    """Official BM25 (one index per pool, as in retrieval/official_bm25.py) scored for query / query+og / query+changed."""
    from rank_bm25 import BM25Okapi
    tok = [[t for t in bm.clean(p).split(" ") if t] for p in passages]
    idx = BM25Okapi(tok)
    q = bm.clean(query)
    out = []
    for ins in (None, ins_og, ins_ch):
        qq = q if ins is None else (q + " " + bm.clean(ins.strip())).strip()
        out.append(idx.get_scores([t for t in qq.split(" ") if t]).tolist())
    return out


def load_structures(path: str) -> dict[tuple[str, str], dict]:
    out = {}
    for line in open(path, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            out[(r["pair_id"], r.get("variant", "changed"))] = r["need"]
    return out


def load_evidence(path: str) -> dict[tuple[str, str], dict[str, str]]:
    out: dict = {}
    for line in open(path, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            out.setdefault((r["pair_id"], r["doc_id"]), {}).update(r["labels"])
    return out


def bootstrap(per_method: dict[str, np.ndarray], n_boot: int, seed: int) -> dict:
    """Paired percentile bootstrap over pairs: the same resampled pair indices for every method."""
    n = len(next(iter(per_method.values())))
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_boot, n))
    res = {}
    for m, v in per_method.items():
        bs = v[idx].mean(axis=1)
        res[m] = (float(v.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)))
    diffs = {}
    for cid, a, b in COMPARISONS:
        if a in per_method and b in per_method:
            d = per_method[a] - per_method[b]
            bs = d[idx].mean(axis=1)
            diffs[cid] = {"a": a, "b": b, "mean": float(d.mean()), "lo": float(np.percentile(bs, 2.5)),
                          "hi": float(np.percentile(bs, 97.5)), "wins": int((d > 1e-12).sum()), "losses": int((d < -1e-12).sum()),
                          "ties": int((np.abs(d) <= 1e-12).sum())}
    return {"methods": res, "diffs": diffs}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--tasks", nargs="+", default=["robust04", "core17", "news21"])
    ap.add_argument("--parser", choices=["p0", "p0plus", "file"], default="p0plus")
    ap.add_argument("--structure", help="structure JSONL for --parser file")
    ap.add_argument("--evidence", choices=["e0", "file"], default="e0")
    ap.add_argument("--evidence-file", nargs="+", help="evidence JSONL file(s) for --evidence file")
    ap.add_argument("--methods", nargs="+", default=ALL_METHODS)
    ap.add_argument("--tag", required=True, help="short run label, e.g. p0plus_e0")
    ap.add_argument("--out", default="experiments/runs")
    ap.add_argument("--report-dir", default="experiments/reports")
    ap.add_argument("--n-boot", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--dump-structure", help="write the structures used (JSONL) to this path")
    ap.add_argument("--weights-file", help="weights JSON from scripts/fit_weights.py (learned on FollowIR-train); default: all 1")
    ap.add_argument("--bm25-cache", default="data/intermediate/bm25_cache", help="cache of official BM25 scores (no corpus text)")
    a = ap.parse_args()

    from structir.annotation.yaml_format import normalize_ws
    from structir.datasets.followir import load_followir_v1
    from structir.evidence.lexical import EVIDENCE_VERSION, LexicalJudge
    from structir.parsing.cue_parser import parse_cues
    from structir.parsing.rule_based import parse_rule_based
    from structir.pipeline import evaluate, write_run
    from structir.reranking.transparent import ROLE_SETS, Weights, score_pool
    from structir.retrieval.official_bm25 import OfficialBM25
    from structir.schemas.ast import Tri
    from structir.schemas.need import need_from_dict, need_to_dict
    from structir.schemas.validation import SchemaError, validate_need
    from structir.utils.hashing import sha256_file, sha256_json
    from structir.utils.seed import set_seed

    set_seed(a.seed)
    weights, unknown_value = Weights(), 0.0
    weights_src = "fixed default (all 1; protocol §6)"
    if a.weights_file:
        wj = json.loads(Path(a.weights_file).read_text())
        weights = Weights(**{k: float(v) for k, v in wj["weights"].items()})
        weights_src = f"learned on FollowIR-train: {a.weights_file} (sha256 {sha256_file(Path(a.weights_file))[:12]})"
    structures = load_structures(a.structure) if a.parser == "file" else None
    evidence_ext = {}
    if a.evidence == "file":
        for p in a.evidence_file or []:
            evidence_ext.update(load_evidence(p))
    judge = LexicalJudge() if a.evidence == "e0" else None
    bm = OfficialBM25()
    cache_dir = Path(a.bm25_cache)
    cache_dir.mkdir(parents=True, exist_ok=True)
    dump = open(a.dump_structure, "w", encoding="utf-8") if a.dump_structure else None
    parser_name = {"p0": "P0 (4 templates)", "p0plus": "P0+ (cue lexicon; test-instruction exposure, see protocol §6)",
                   "file": f"file:{a.structure}"}[a.parser]
    evidence_name = EVIDENCE_VERSION if a.evidence == "e0" else "file:" + ",".join(a.evidence_file or [])

    report: dict = {"tag": a.tag, "parser": parser_name, "evidence": evidence_name, "weights": weights.__dict__, "weights_source": weights_src,
                    "unknown_value": unknown_value, "n_boot": a.n_boot, "seed": a.seed, "tasks": {}}
    for task in a.tasks:
        t0 = time.time()
        ds = load_followir_v1(Path(a.raw) / "eval_mteb1.7.27" / task, task)
        ds_hash = sha256_json(json.loads(ds.provenance["file_sha256"]))
        cache_f = cache_dir / f"{task}_{ds_hash[:12]}.json"
        bm25 = json.loads(cache_f.read_text()) if cache_f.exists() else {}
        runs = {m: {} for m in a.methods}
        traces = {m: {} for m in a.methods}
        stats = {"atoms": {"must": 0, "must_not": 0, "conditional": 0}, "pairs_structure_differs": 0, "fallbacks": 0,
                 "true_labels": 0, "labels": 0}
        for i, t in enumerate(ds.topics, 1):
            if t.pair_id not in bm25:
                bm25[t.pair_id] = bm25_three(bm, t.query, t.instruction("og"), t.instruction("changed"), [ds.corpus[d] for d in t.pool])
            s_q, s_og, s_ch = (dict(zip(t.pool, s)) for s in bm25[t.pair_id])
            if "B0_bm25_query" in runs:
                runs["B0_bm25_query"][t.run_id("og")] = s_q
                runs["B0_bm25_query"][t.run_id("changed")] = s_q
            if "B2_bm25_query_plus_instruction" in runs:
                runs["B2_bm25_query_plus_instruction"][t.run_id("og")] = s_og
                runs["B2_bm25_query_plus_instruction"][t.run_id("changed")] = s_ch
            pid = f"{task}/{t.pair_id}"
            needs, atom_sets = {}, {}
            for v in ("og", "changed"):
                ins = t.instruction(v)
                try:
                    if a.parser == "p0":
                        need = parse_rule_based(ins, t.query, {"pair_id": pid, "variant": v})
                        validate_need(need, ins)
                    elif a.parser == "p0plus":
                        need = parse_cues(ins, t.query, {"pair_id": pid, "variant": v})
                        validate_need(need, ins)
                    else:
                        rec = structures.get((pid, v))
                        if rec is None:
                            raise SchemaError(f"no structure for {pid} {v}")
                        need = need_from_dict(rec)
                        validate_need(need, normalize_ws(ins))
                    needs[v] = need
                    atom_sets[v] = {x.evidence_quote or x.text for x in need.atoms()}
                    for role in ("must", "must_not", "conditional"):
                        stats["atoms"][role] += len(getattr(need, role))
                    if dump:
                        dump.write(json.dumps({"pair_id": pid, "variant": v, "need": need_to_dict(need)}, ensure_ascii=False) + "\n")
                except SchemaError as e:
                    needs[v] = e
                    stats["fallbacks"] += 1
            if not any(isinstance(n, SchemaError) for n in needs.values()) and atom_sets["og"] != atom_sets["changed"]:
                stats["pairs_structure_differs"] += 1
            # evidence for all atoms of both variants, keyed by quote
            quotes = sorted(set().union(*[atom_sets.get(v, set()) for v in ("og", "changed")]))
            if a.evidence == "e0":
                pstems = {d: judge.stems(ds.corpus[d]) for d in t.pool} if quotes else {}
                lab = judge.label_pool([(q, q) for q in quotes], pstems) if quotes else {d: {} for d in t.pool}
            else:
                lab = {}
                for d in t.pool:
                    row = evidence_ext.get((pid, d), {})
                    lab[d] = {q: Tri(str(row[q]).lower()) if q in row else Tri.UNKNOWN for q in quotes}
            for d in t.pool:
                for q in quotes:
                    stats["labels"] += 1
                    stats["true_labels"] += lab[d][q] is Tri.TRUE
            for v in ("og", "changed"):
                need = needs[v]
                rid = t.run_id(v)
                for m, rs in A_METHODS.items():
                    if m not in runs:
                        continue
                    if isinstance(need, SchemaError):
                        runs[m][rid] = s_og if v == "og" else s_ch
                        traces[m][rid] = {"fallback": str(need)}
                        continue
                    qmap = {x.id: (x.evidence_quote or x.text) for x in need.atoms()}
                    ev = {d: {aid: lab[d][q] for aid, q in qmap.items()} for d in t.pool}
                    runs[m][rid] = score_pool(s_q, need, ev, ROLE_SETS[rs], weights, unknown_value)
                    traces[m][rid] = {"need": need_to_dict(need),
                                      "evidence": {d: {aid: x.value for aid, x in e.items() if x is not Tri.UNKNOWN}
                                                   for d, e in ev.items() if any(x is not Tri.UNKNOWN for x in e.values())}}
            if i % 10 == 0:
                print(f"  [{task}] {i}/{len(ds.topics)} pairs ({time.time() - t0:.0f}s)", flush=True)
        cache_f.write_text(json.dumps(bm25))

        per_pair_pm, per_pair_std, summary = {}, {}, {}
        for m in a.methods:
            met = evaluate(ds, runs[m], "doc_id_desc")
            met["p_mrr_insertion_tiebreak"] = evaluate(ds, runs[m], "insertion")["p_mrr"]
            met["primary_metric"] = PRIMARY[task]
            pt = met["_per_topic"]
            per_pair_pm[m] = np.array([r["p_mrr"] if r["p_mrr"] is not None else 0.0 for r in pt])
            per_pair_std[m] = np.array([r[PRIMARY[task]] for r in pt])
            summary[m] = {k: v for k, v in met.items() if not k.startswith("_")}
            run_dir = Path(a.out) / f"structir_{task}_{m}_{a.tag}_seed{a.seed}"
            extra = {"dataset_hash": ds_hash, "qrels_source": "v1 jsonl", "parser": parser_name if m.startswith("A") else None,
                     "evidence": evidence_name if m.startswith("A") else None, "protocol": "docs/evaluation_protocol.md",
                     "protocol_sha256": sha256_file(REPO / "docs" / "evaluation_protocol.md")}
            cfg = {"task": task, "method": m, "seed": a.seed, "tag": a.tag, "parser": a.parser, "evidence": a.evidence,
                   "weights": weights.__dict__, "weights_source": weights_src, "unknown_value": unknown_value, "tie_break": "doc_id_desc"}
            write_run(run_dir, ds, m, cfg, runs[m], traces[m], met, a.seed, REPO,
                      warning="REAL FollowIR pool. Machine structure (no human gold) and the evidence named in the manifest.",
                      extra_manifest=extra)
        boot_pm = bootstrap(per_pair_pm, a.n_boot, a.seed)
        boot_std = bootstrap(per_pair_std, a.n_boot, a.seed)
        report["tasks"][task] = {"n_pairs": len(ds.topics), "stats": stats, "summary": summary,
                                 "bootstrap_p_mrr": boot_pm, "bootstrap_primary": boot_std, "seconds": round(time.time() - t0)}
        print(f"[{task}] done in {time.time() - t0:.0f}s; structure differs og/changed in {stats['pairs_structure_differs']}/{len(ds.topics)} pairs; "
              f"atoms {stats['atoms']}; TRUE labels {stats['true_labels']}/{stats['labels']}", flush=True)
        for m in a.methods:
            pm, lo, hi = boot_pm["methods"][m]
            sm, slo, shi = boot_std["methods"][m]
            print(f"  {m:34s} p-MRR {pm*100:+6.2f} [{lo*100:+6.2f}, {hi*100:+6.2f}]   {METRIC_NAME[task]} {sm*100:6.2f} [{slo*100:6.2f}, {shi*100:6.2f}]", flush=True)
    if dump:
        dump.close()
    rd = Path(a.report_dir)
    rd.mkdir(parents=True, exist_ok=True)
    (rd / f"structir_{a.tag}.json").write_text(json.dumps(report, indent=1, sort_keys=True))
    (rd / f"structir_{a.tag}.md").write_text(render_md(report))
    print(f"report: {rd / f'structir_{a.tag}.md'}")
    return 0


def render_md(r: dict) -> str:
    L = [f"# StructIR results: `{r['tag']}`", "",
         f"Parser: {r['parser']}. Evidence: {r['evidence']}. Weights {r['weights']} ({r.get('weights_source', 'fixed')}), UNKNOWN = {r['unknown_value']}.",
         f"Official FollowIR rerank pools (1000 passages/query). 95% paired bootstrap percentile intervals over pairs, "
         f"{r['n_boot']} resamples, seed {r['seed']}. All values x100. Protocol: docs/evaluation_protocol.md.", ""]
    for task, d in r["tasks"].items():
        st = d["stats"]
        L += [f"## {task} ({d['n_pairs']} pairs)", "",
              f"Structure differs between the original and changed instruction in {st['pairs_structure_differs']}/{d['n_pairs']} pairs. "
              f"Atoms (both variants): {st['atoms']}. Fallbacks to B2: {st['fallbacks']}. TRUE evidence labels: {st['true_labels']}/{st['labels']}.", "",
              f"| Method | p-MRR (primary) | 95% CI | {METRIC_NAME[task]} corrected | 95% CI | {METRIC_NAME[task]} paper-protocol |",
              "|---|---:|---|---:|---|---:|"]
        for m, (pm, lo, hi) in d["bootstrap_p_mrr"]["methods"].items():
            sm, slo, shi = d["bootstrap_primary"]["methods"][m]
            pp = d["summary"][m][PRIMARY_CQ[task].replace("ap_", "map_").replace("ndcg5_og_on", "ndcg5_og_on")]
            L.append(f"| {m} | {pm*100:+.2f} | [{lo*100:+.2f}, {hi*100:+.2f}] | {sm*100:.2f} | [{slo*100:.2f}, {shi*100:.2f}] | {pp*100:.2f} |")
        L += ["", "Principal comparisons (difference a - b; wins/losses/ties over pairs):", "",
              "| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |", "|---|---|---:|---|---|---:|---|"]
        for cid, x in d["bootstrap_p_mrr"]["diffs"].items():
            y = d["bootstrap_primary"]["diffs"][cid]
            L.append(f"| {cid} | {x['a']} - {x['b']} | {x['mean']*100:+.2f} | [{x['lo']*100:+.2f}, {x['hi']*100:+.2f}] | "
                     f"{x['wins']}/{x['losses']}/{x['ties']} | {y['mean']*100:+.2f} | [{y['lo']*100:+.2f}, {y['hi']*100:+.2f}] |")
        L.append("")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    sys.exit(main())
