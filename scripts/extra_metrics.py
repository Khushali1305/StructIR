"""Additional metrics from the proposal slides (nDCG@10, Recall@10/100, MRR) and an exploratory complexity breakdown.

Both are ADDITIONAL to the frozen protocol (primary = p-MRR per dataset): computed after the main results were known, and
labelled exploratory. Rankings are read from existing run folders (predictions.trec) or the B1 neural cache; nothing is re-scored.

  python scripts/extra_metrics.py --config "P1+E2=experiments/runs/structir_{task}_{method}_p1_e2_seed0" ... --out experiments/reports/extra_metrics
Each --config is LABEL=PATTERN with {task} and {method}; methods B0/B2/A0-A4 are looked up per pattern.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

TASKS = ["robust04", "core17", "news21"]
METHODS = ["B0_bm25_query", "B2_bm25_query_plus_instruction", "A0_topic", "A1_topic_must", "A2_topic_must_not",
           "A3_topic_must_must_not", "A4_full"]
NEG = re.compile(r"\b(not|no|exclude|excluding|omit|ignore|disregard|irrelevant|without|avoid|except|unless|nor)\b", re.I)


def read_trec(path: Path) -> dict[str, dict[str, float]]:
    runs: dict = defaultdict(dict)
    for line in open(path):
        q, _, d, _, s, _ = line.split()
        runs[q][d] = float(s)
    return runs


def ranked(run: dict[str, float]) -> list[str]:
    return [d for d, _ in sorted(run.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)]


def recall_at(qrels, order, k):
    rel = {d for d, g in qrels.items() if g > 0}
    return len(rel & set(order[:k])) / len(rel) if rel else 0.0


def mrr(qrels, order):
    for i, d in enumerate(order, 1):
        if qrels.get(d, 0) > 0:
            return 1.0 / i
    return 0.0


def boot(v: np.ndarray, n=10000, seed=0):
    idx = np.random.default_rng(seed).integers(0, len(v), size=(n, len(v)))
    b = v[idx].mean(axis=1)
    return float(v.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--config", nargs="+", required=True)
    ap.add_argument("--neural-cache", help="dir with <task>_<qid>.json B1 scores (optional)")
    ap.add_argument("--atoms-structure", default="data/intermediate/structure_p0plus.jsonl",
                    help="structure file used ONLY to count constraints for the complexity strata (P0+ covers every instruction)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    from structir.datasets.followir import load_followir_v1
    from structir.evaluation.ir_metrics import ndcg_at_k
    from structir.evaluation.pmrr import p_mrr
    from structir.schemas.need import need_from_dict

    natoms = {}
    for l in open(a.atoms_structure):
        r = json.loads(l)
        n = need_from_dict(r["need"])
        natoms[(r["pair_id"], r["variant"])] = (len(n.must), len(n.must_not), len(n.conditional))

    rows_metrics, rows_strata = [], []
    for task in TASKS:
        ds = load_followir_v1(Path(a.raw) / "eval_mteb1.7.27" / task, task)
        systems: dict[str, dict] = {}
        for cfg in a.config:
            label, pat = cfg.split("=", 1)
            for m in METHODS:
                p = Path(pat.format(task=task, method=m)) / "predictions.trec"
                if p.exists():
                    key = m if m.startswith("B") else f"{m} [{label}]"
                    systems.setdefault(key, read_trec(p))
        if a.neural_cache:
            for name, k in (("B1_dense_query", "B1_dense_query|q"), ("B1b_dense_query_plus_instruction", None)):
                runs = {}
                for t in ds.topics:
                    c = json.loads((Path(a.neural_cache) / f"{task}_{t.pair_id}.json").read_text())
                    for v in ("og", "changed"):
                        key = k or f"{name}|{v}"
                        runs[t.run_id(v)] = dict(zip(t.pool, c[key]))
                systems[name] = runs
        # per-pair features for strata
        feats = {}
        for t in ds.topics:
            pid = f"{task}/{t.pair_id}"
            og, ch = t.instruction("og"), t.instruction("changed")
            added = " ".join(set(ch.split()) - set(og.split()))
            a_og, a_ch = natoms.get((pid, "og"), (0, 0, 0)), natoms.get((pid, "changed"), (0, 0, 0))
            feats[t.pair_id] = {"edit_has_negation": bool(NEG.search(added)), "n_constraints_changed": sum(a_ch),
                                "n_must_not_added": a_ch[1] - a_og[1], "words_changed": len(ch.split())}
        for name, runs in systems.items():
            per = defaultdict(list)
            og_runs = {t.pair_id: runs[t.run_id("og")] for t in ds.topics}
            ch_runs = {t.pair_id: runs[t.run_id("changed")] for t in ds.topics}
            pm = p_mrr(og_runs, ch_runs, {t.pair_id: t.changed_docs for t in ds.topics}, "doc_id_desc")["per_query"]
            for t in ds.topics:
                order = ranked(og_runs[t.pair_id])
                q = t.qrels("og")
                per["ndcg10"].append(ndcg_at_k(q, og_runs[t.pair_id], 10))
                per["recall10"].append(recall_at(q, order, 10))
                per["recall100"].append(recall_at(q, order, 100))
                per["mrr"].append(mrr(q, order))
                per["p_mrr"].append(pm.get(t.pair_id, 0.0))
            row = {"task": task, "system": name}
            for k, v in per.items():
                row[k] = boot(np.array(v))
            rows_metrics.append(row)
            # strata (exploratory)
            pmv = np.array(per["p_mrr"])
            ids = [t.pair_id for t in ds.topics]
            nc = np.array([feats[i]["n_constraints_changed"] for i in ids])
            ng = np.array([feats[i]["edit_has_negation"] for i in ids])
            ma = np.array([feats[i]["n_must_not_added"] for i in ids])
            for sname, mask in (("edit has negation", ng), ("edit has no negation", ~ng),
                                ("adds >=1 MUST_NOT (P0+ count)", ma >= 1), ("adds no MUST_NOT", ma < 1),
                                ("<=2 constraints", nc <= 2), ("3-4 constraints", (nc >= 3) & (nc <= 4)), (">=5 constraints", nc >= 5)):
                if mask.sum():
                    rows_strata.append({"task": task, "system": name, "stratum": sname, "n": int(mask.sum()),
                                        "p_mrr": float(pmv[mask].mean())})
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".json").write_text(json.dumps({"metrics": rows_metrics, "strata": rows_strata}, indent=1))
    L = ["# Additional metrics and complexity strata (EXPLORATORY; not part of the frozen protocol)", "",
         "Original-instruction ranking vs original qrels. x100, 95% paired bootstrap CI over pairs (10,000, seed 0).", ""]
    for task in TASKS:
        L += [f"## {task}", "", "| System | nDCG@10 | Recall@10 | Recall@100 | MRR | p-MRR |", "|---|---|---|---|---|---|"]
        for r in rows_metrics:
            if r["task"] == task:
                f = lambda k: f"{r[k][0]*100:.1f} [{r[k][1]*100:.1f}, {r[k][2]*100:.1f}]"  # noqa: E731
                L.append(f"| {r['system']} | {f('ndcg10')} | {f('recall10')} | {f('recall100')} | {f('mrr')} | {f('p_mrr')} |")
        L.append("")
    L += ["## Complexity strata: mean p-MRR x100 (n pairs)", "", "| Task | System | Stratum | n | p-MRR |", "|---|---|---|---:|---:|"]
    for r in rows_strata:
        L.append(f"| {r['task']} | {r['system']} | {r['stratum']} | {r['n']} | {r['p_mrr']*100:+.1f} |")
    out.with_suffix(".md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:60]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
