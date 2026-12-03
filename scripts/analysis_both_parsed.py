"""EXPLORATORY, defined after seeing results (2026-12-03): p1_e2 restricted to pairs where BOTH og and changed parsed under P1.

Reads the existing run artifacts (experiments/runs/structir_<task>_<method>_<tag>_seed0/per_topic.jsonl), no re-ranking.
Same paired percentile bootstrap as scripts/run_structir.py (imported, 10,000 resamples, seed 0), over the subset's pairs
in per_topic.jsonl order. First checks that the full set reproduces the report's numbers.

  python scripts/analysis_both_parsed.py --structure data/intermediate/structure_P1.jsonl --tag p1_e2
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
from run_structir import ALL_METHODS, METRIC_NAME, PRIMARY, bootstrap  # noqa: E402

TASKS = ["robust04", "core17", "news21"]


def load(task: str, m: str, tag: str) -> list[dict]:
    p = REPO / "experiments" / "runs" / f"structir_{task}_{m}_{tag}_seed0" / "per_topic.jsonl"
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def arrays(rows_by_m: dict, keep: set | None, task: str):
    pm, std = {}, {}
    for m, rows in rows_by_m.items():
        sel = [r for r in rows if keep is None or r["pair_id"] in keep]
        pm[m] = np.array([r["p_mrr"] if r["p_mrr"] is not None else 0.0 for r in sel])
        std[m] = np.array([r[PRIMARY[task]] for r in sel])
    return pm, std


def fmt(v):
    return f"{v * 100:+.2f}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--structure", default="data/intermediate/structure_P1.jsonl")
    ap.add_argument("--tag", default="p1_e2")
    ap.add_argument("--report", default="experiments/reports/structir_p1_e2_bothparsed_exploratory")
    ap.add_argument("--n-boot", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()

    variants = defaultdict(set)
    for l in open(REPO / a.structure, encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            variants[r["pair_id"]].add(r["variant"])
    both = defaultdict(set)
    for pid, v in variants.items():
        if {"og", "changed"} <= v:
            task, tid = pid.split("/", 1)
            both[task].add(tid)

    out = {"label": "exploratory, defined after seeing results", "tag": a.tag, "structure": a.structure,
           "n_boot": a.n_boot, "seed": a.seed, "tasks": {}}
    md = [f"# EXPLORATORY, defined after seeing results: `{a.tag}` on pairs where both og and changed parsed (P1)", "",
          f"Subset from {a.structure} (pairs with both an `og` and a `changed` structure). Re-scored from the existing per_topic.jsonl "
          f"of each run; same paired percentile bootstrap as run_structir.py ({a.n_boot} resamples, seed {a.seed}). All values x100. "
          "Not part of the frozen protocol; no decision rule.", ""]
    for task in TASKS:
        rows_by_m = {m: load(task, m, a.tag) for m in ALL_METHODS}
        ids = [r["pair_id"] for r in rows_by_m["A4_full"]]
        assert all([r["pair_id"] for r in rows_by_m[m]] == ids for m in ALL_METHODS), "pair order differs"
        # sanity: full set reproduces the report
        pm_full, std_full = arrays(rows_by_m, None, task)
        bf = bootstrap(pm_full, a.n_boot, a.seed)
        keep = both[task] & set(ids)
        assert keep == both[task], f"{task}: structure ids not in runs: {both[task] - set(ids)}"
        pm, std = arrays(rows_by_m, keep, task)
        bpm, bstd = bootstrap(pm, a.n_boot, a.seed), bootstrap(std, a.n_boot, a.seed)
        out["tasks"][task] = {"n_pairs_total": len(ids), "n_pairs_both_parsed": len(keep), "pair_ids": sorted(keep),
                              "full_set_check_A4_p_mrr": bf["methods"]["A4_full"],
                              "bootstrap_p_mrr": bpm, "bootstrap_primary": bstd}
        md += [f"## {task}: {len(keep)}/{len(ids)} pairs", "",
               f"Full-set check (all {len(ids)} pairs): A4 p-MRR {fmt(bf['methods']['A4_full'][0])} "
               f"[{fmt(bf['methods']['A4_full'][1])}, {fmt(bf['methods']['A4_full'][2])}].", "",
               f"| Method | p-MRR | 95% CI | {METRIC_NAME[task]} corrected | 95% CI |", "|---|---:|---|---:|---|"]
        for m in ALL_METHODS:
            p, s = bpm["methods"][m], bstd["methods"][m]
            md.append(f"| {m} | {fmt(p[0])} | [{fmt(p[1])}, {fmt(p[2])}] | {s[0] * 100:.2f} | [{s[1] * 100:.2f}, {s[2] * 100:.2f}] |")
        md += ["", "| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |", "|---|---|---:|---|---|---:|---|"]
        for cid, d in bpm["diffs"].items():
            s = bstd["diffs"][cid]
            md.append(f"| {cid} | {d['a']} - {d['b']} | {fmt(d['mean'])} | [{fmt(d['lo'])}, {fmt(d['hi'])}] | "
                      f"{d['wins']}/{d['losses']}/{d['ties']} | {fmt(s['mean'])} | [{fmt(s['lo'])}, {fmt(s['hi'])}] |")
        md.append("")
    Path(REPO / (a.report + ".json")).write_text(json.dumps(out, indent=1))
    Path(REPO / (a.report + ".md")).write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
