"""Inspect downloaded FollowIR datasets (both MTEB layouts) and resolve the open items in docs/reproduction_audit.md.

Run:  python scripts/inspect_followir.py --raw data/raw --report data/manifests/inspection_report.json
Needs: pip install pandas pyarrow

Prints only counts, column names, ids and truncated INSTRUCTION samples -- never corpus text (licensing).
Schemas are detected by column-name candidates, not assumed; anything not found is reported, not guessed.
Written against the schemas in the MTEB 1.7.27/2.26.23 sources and the file layout you downloaded; the
real-data behaviour of this script is verified only on a small mock (tests/test_inspect_followir.py).
"""
from __future__ import annotations

import argparse
import json
import statistics as st
import traceback
from collections import Counter
from pathlib import Path

import pandas as pd

TASKS = ("robust04", "core17", "news21")


def pick(df: pd.DataFrame, *cands: str) -> str:
    low = {c.lower(): c for c in df.columns}
    for c in cands:
        if c.lower() in low:
            return low[c.lower()]
    raise KeyError(f"none of {cands} in columns {list(df.columns)}")


def dist(xs) -> dict:
    xs = list(xs)
    return {"min": min(xs), "median": st.median(xs), "max": max(xs), "n": len(xs)} if xs else {"n": 0}


def read_jsonl(p: Path) -> pd.DataFrame:
    return pd.read_json(p, lines=True, dtype=False)


def qrels_map(p: Path) -> dict[tuple[str, str], float]:
    df = read_jsonl(p)
    q, d, s = pick(df, "query-id", "query_id", "qid"), pick(df, "corpus-id", "corpus_id", "doc_id", "pid"), pick(df, "score", "relevance")
    return {(str(a), str(b)): float(c) for a, b, c in zip(df[q], df[d], df[s])}


def corpus_ids(p: Path) -> set[str]:
    ids = set()
    with open(p, encoding="utf-8") as f:
        for line in f:
            ids.add(str(json.loads(line).get("_id")))
    return ids


def split_suffix(qid: str) -> tuple[str, str | None]:
    for suf in ("-og", "-changed"):
        if qid.endswith(suf):
            return qid[: -len(suf)], suf[1:]
    return qid, None


def inspect_v1(d: Path) -> dict:
    rep: dict = {}
    qdf = read_jsonl(d / "queries.jsonl")
    rep["queries"] = {"n": len(qdf), "columns": list(qdf.columns)}
    qid_c = pick(qdf, "_id", "id", "query-id")
    i_og, i_ch = pick(qdf, "instruction_og"), pick(qdf, "instruction_changed")
    rep["queries"]["empty_instruction_og"] = int((qdf[i_og].astype(str).str.strip() == "").sum())
    rep["queries"]["empty_instruction_changed"] = int((qdf[i_ch].astype(str).str.strip() == "").sum())
    rep["queries"]["identical_og_changed"] = int((qdf[i_og] == qdf[i_ch]).sum())
    rep["queries"]["duplicate_ids"] = int(qdf[qid_c].astype(str).duplicated().sum())
    r0 = qdf.iloc[0]
    rep["queries"]["sample"] = {"id": str(r0[qid_c]), "instruction_og": str(r0[i_og])[:160], "instruction_changed": str(r0[i_ch])[:160]}
    qids = set(qdf[qid_c].astype(str))

    og, ch = qrels_map(d / "qrels_og" / "test.jsonl"), qrels_map(d / "qrels_changed" / "test.jsonl")
    rep["qrels"] = {
        "rows_og": len(og), "rows_changed": len(ch),
        "same_key_set": set(og) == set(ch), "only_in_og": len(set(og) - set(ch)), "only_in_changed": len(set(ch) - set(og)),
        "score_values_og": dict(Counter(og.values())), "score_values_changed": dict(Counter(ch.values())),
        "relevant_og": sum(v > 0 for v in og.values()), "relevant_changed": sum(v > 0 for v in ch.values()),
        "query_ids_match_queries": {str(k[0]) for k in og} == qids,
    }
    diff = [k for k in og if k in ch and og[k] != ch[k]]
    rep["changed_docs"] = {
        "total": len(diff),
        "narrowing_og_rel_to_changed_nonrel": sum(og[k] > 0 and ch[k] <= 0 for k in diff),
        "widening_og_nonrel_to_changed_rel": sum(og[k] <= 0 and ch[k] > 0 for k in diff),
        "regrade_both_rel": sum(og[k] > 0 and ch[k] > 0 for k in diff),
        "per_query": dist(Counter(k[0] for k in diff).values()),
        "queries_with_zero_changed": len(qids - {k[0] for k in diff}),
    }
    flags = []
    if rep["qrels"]["relevant_og"] < rep["qrels"]["relevant_changed"]:
        flags.append("UNEXPECTED: qrels_changed has MORE relevant docs than qrels_og (edits should only narrow) -> possible label swap in the data")
    if rep["changed_docs"]["widening_og_nonrel_to_changed_rel"]:
        flags.append("UNEXPECTED: some docs become relevant under the changed instruction")
    if not rep["qrels"]["same_key_set"]:
        flags.append("qrels_og/qrels_changed cover different (query, doc) pairs (official loader would KeyError)")

    tr = read_jsonl(d / "top_ranked.jsonl")
    tq = pick(tr, "qid", "query-id", "query_id")
    tp = pick(tr, "pid", "corpus-id", "doc_id", "corpus_ids", "pids")
    if tr[tp].map(lambda x: isinstance(x, list)).any():
        tr = tr.explode(tp)
    pool: dict[str, set[str]] = {}
    for a, b in zip(tr[tq].astype(str), tr[tp].astype(str)):
        pool.setdefault(a, set()).add(b)
    judged = {k for k in og}
    rel = {k for k, v in og.items() if v > 0}
    inpool = lambda keys: sum(k[1] in pool.get(k[0], ()) for k in keys) / max(len(keys), 1)  # noqa: E731
    rep["top_ranked"] = {"columns": list(tr.columns), "queries": len(pool), "pool_size": dist(len(v) for v in pool.values()),
                         "frac_judged_in_pool": inpool(judged), "frac_relevant_og_in_pool": inpool(rel),
                         "frac_changed_docs_in_pool": inpool(set(diff)), "query_ids_match_queries": set(pool) == qids}

    cids = corpus_ids(d / "corpus.jsonl")
    all_pool = set().union(*pool.values()) if pool else set()
    rep["corpus"] = {"n_docs": len(cids), "sample_ids": sorted(cids)[:3],
                     "frac_pool_ids_in_corpus": len(all_pool & cids) / max(len(all_pool), 1),
                     "frac_qrel_docs_in_corpus": len({k[1] for k in og} & cids) / max(len({k[1] for k in og}), 1)}
    rep["flags"] = flags
    rep["_og"], rep["_ch"], rep["_diff"] = og, ch, diff   # stripped before writing the report
    return rep


def inspect_v2(d: Path) -> dict:
    rep: dict = {"configs": {}}
    tables = {}
    for sub in sorted(p for p in d.iterdir() if p.is_dir() and not p.name.startswith(".")):
        files = sorted(sub.glob("*.parquet"))
        if files:
            df = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
            tables[sub.name] = df
            rep["configs"][sub.name] = {"rows": len(df), "columns": list(df.columns)}
    rep["has_instruction_config"] = "instruction" in tables
    if "qrels" in tables:
        df = tables["qrels"]
        q, s = pick(df, "query-id", "query_id", "qid"), pick(df, "score", "relevance")
        by = Counter()
        for qid, sc in zip(df[q].astype(str), df[s]):
            by[split_suffix(qid)[1]] += int(sc > 0)
        rep["relevant_by_variant_suffix"] = {str(k): v for k, v in by.items()}
    if "qrel_diff" in tables:
        df = tables["qrel_diff"]
        q = pick(df, "query-id", "query_id", "qid")
        dc = pick(df, "corpus-ids", "corpus_ids", "corpus-id", "doc_ids")
        pairs = set()
        for qid, docs in zip(df[q].astype(str), df[dc]):
            docs = list(docs) if hasattr(docs, "__iter__") and not isinstance(docs, str) else [docs]
            pairs |= {(split_suffix(qid)[0], str(x)) for x in docs}
        rep["_diff_pairs"] = pairs
        rep["qrel_diff_pairs"] = len(pairs)
    return rep


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--report", default="data/manifests/inspection_report.json")
    a = ap.parse_args()
    raw = Path(a.raw)
    report: dict = {}
    for t in TASKS:
        print(f"\n===== {t} =====")
        entry: dict = {}
        v1, v2 = None, None
        for name, fn, sub in (("mteb1.7.27", inspect_v1, "eval_mteb1.7.27"), ("mteb2.26.23", inspect_v2, "eval_mteb2.26.23")):
            path = raw / sub / t
            try:
                r = fn(path)
                entry[name] = {k: v for k, v in r.items() if not k.startswith("_")}
                v1, v2 = (r, v2) if name == "mteb1.7.27" else (v1, r)
                print(f"[{name}] " + json.dumps(entry[name], indent=1, default=str)[:3500])
            except Exception as e:  # report and continue
                entry[name] = {"ERROR": f"{type(e).__name__}: {e}"}
                print(f"[{name}] ERROR {type(e).__name__}: {e}")
                traceback.print_exc(limit=2)
        if v1 and v2 and "_diff_pairs" in v2:
            a1, a2 = set(v1["_diff"]), v2["_diff_pairs"]
            entry["cross_version"] = {"changed_pairs_v1": len(a1), "changed_pairs_v2": len(a2), "identical_sets": a1 == a2,
                                      "only_v1": len(a1 - a2), "only_v2": len(a2 - a1)}
            if "relevant_by_variant_suffix" in v2:
                entry["cross_version"]["v1_relevant"] = {"og": v1["qrels"]["relevant_og"], "changed": v1["qrels"]["relevant_changed"]}
                entry["cross_version"]["v2_relevant"] = v2["relevant_by_variant_suffix"]
            print("[cross-version]", json.dumps(entry["cross_version"], default=str))
        report[t] = entry
    Path(a.report).parent.mkdir(parents=True, exist_ok=True)
    Path(a.report).write_text(json.dumps(report, indent=1, default=str))
    print(f"\nreport written: {a.report}  (send this file back; it contains no corpus text)")


if __name__ == "__main__":
    main()
