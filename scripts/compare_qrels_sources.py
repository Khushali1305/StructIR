"""Compare every available copy of the FollowIR qrels (v1 .tsv, v1 .jsonl, v2 parquet) at (query, doc) level, and
print the dataset-card YAML headers (config->file mapping and license) of all downloaded folders.

Why: scripts/check_mteb_loader.py found that for News21 the v1 `qrels_changed/test.tsv` has 666 relevant rows while
`qrels_changed/test.jsonl` (and the v2 data) have 523. This script says exactly which pairs differ and which file
the Hugging Face `qrels_changed` config actually points to.

Run:  python scripts/compare_qrels_sources.py --raw data/raw          (needs: pip install pandas pyarrow)
Prints only counts, ids and dataset-card YAML -- no corpus text.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

import pandas as pd

TASKS = ("robust04", "core17", "news21")


def load_tsv(p: Path) -> dict:
    out = {}
    with open(p, encoding="utf-8", newline="") as f:
        next(f)
        for r in csv.reader(f, delimiter="\t"):
            if len(r) >= 3:
                out[(r[0], r[1])] = float(r[2])
    return out


def load_jsonl(p: Path) -> dict:
    out = {}
    with open(p, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            out[(str(r["query-id"]), str(r["corpus-id"]))] = float(r["score"])
    return out


def load_v2(d: Path) -> dict:
    df = pd.concat([pd.read_parquet(f) for f in sorted((d / "qrels").glob("*.parquet"))], ignore_index=True)
    out = {"og": {}, "changed": {}}
    for q, c, s in zip(df["query-id"].astype(str), df["corpus-id"].astype(str), df["score"]):
        for suf in ("og", "changed"):
            if q.endswith("-" + suf):
                out[suf][(q[: -len(suf) - 1], c)] = float(s)
    return out


def compare(a: dict, b: dict) -> dict:
    keys = set(a) & set(b)
    diffs = [k for k in keys if a[k] != b[k]]
    trans = Counter((a[k], b[k]) for k in diffs)
    return {"rows_a": len(a), "rows_b": len(b), "only_a": len(set(a) - set(b)), "only_b": len(set(b) - set(a)),
            "score_mismatches": len(diffs),
            "top_transitions_a_to_b": [[list(t), n] for t, n in trans.most_common(8)],
            "queries_with_mismatch": len({k[0] for k in diffs}),
            "example_query_ids": sorted({k[0] for k in diffs})[:10]}


def rel(d: dict) -> int:
    return sum(v > 0 for v in d.values())


def card_header(readme: Path, max_lines: int = 600) -> str:
    lines = readme.read_text(encoding="utf-8", errors="replace").splitlines()
    if not lines or lines[0].strip() != "---":
        return "(no YAML front matter)"
    out = []
    for ln in lines[1:max_lines]:
        if ln.strip() == "---":
            break
        out.append(ln)
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--report", default="data/manifests/qrels_source_comparison.json")
    a = ap.parse_args()
    raw = Path(a.raw)
    report: dict = {}
    for t in TASKS:
        v1, v2d = raw / "eval_mteb1.7.27" / t, raw / "eval_mteb2.26.23" / t
        print(f"\n===== {t} =====")
        src = {}
        for var in ("og", "changed"):
            src[f"v1_tsv_{var}"] = load_tsv(v1 / f"qrels_{var}" / "test.tsv")
            src[f"v1_jsonl_{var}"] = load_jsonl(v1 / f"qrels_{var}" / "test.jsonl")
        v2 = load_v2(v2d)
        for var in ("og", "changed"):
            src[f"v2_{var}"] = v2[var]
        entry = {"relevant": {k: rel(v) for k, v in src.items()}, "comparisons": {}}
        print("relevant counts:", json.dumps(entry["relevant"]))
        for var in ("og", "changed"):
            for x, y in ((f"v1_tsv_{var}", f"v1_jsonl_{var}"), (f"v1_jsonl_{var}", f"v2_{var}"), (f"v1_tsv_{var}", f"v2_{var}")):
                entry["comparisons"][f"{x} vs {y}"] = c = compare(src[x], src[y])
                flag = "same" if c["score_mismatches"] == 0 and not c["only_a"] and not c["only_b"] else "DIFFERENT"
                print(f"  {x:18s} vs {y:18s}: {flag:9s} mismatches={c['score_mismatches']} only_a={c['only_a']} only_b={c['only_b']} queries={c['queries_with_mismatch']}")
        c = compare(src["v1_tsv_changed"], src["v1_tsv_og"])
        entry["tsv_changed_vs_tsv_og_identical_rows"] = c["rows_a"] - c["score_mismatches"]
        report[t] = entry
        for label, base in (("v1", v1), ("v2", v2d)):
            cards = {}
            for rd in sorted(base.glob("README.md")):
                cards[str(rd)] = card_header(rd)
                print(f"\n--- {label} dataset card YAML ({rd}) ---\n{cards[str(rd)]}")
            report[t][f"{label}_card_yaml"] = cards
    Path(a.report).parent.mkdir(parents=True, exist_ok=True)
    Path(a.report).write_text(json.dumps(report, indent=1))
    print(f"\nreport written: {a.report}")


if __name__ == "__main__":
    main()
