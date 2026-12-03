"""Diagnose the gap between our BM25 standard-metric average and the paper's (22.4 vs 13.2 on 2026-11-17).

Hypothesis H1 (from the audited MTEB 1.7.27 loader bug): the paper's / MTEB's "original" scores were computed against the
CHANGED qrels. This script scores every saved ranking against BOTH qrels variants and several metrics, then prints the
cross-task average of the paper's primary metric (MAP for Robust04/Core17, nDCG@5 for News21) for each combination.
It reads saved runs (predictions.trec) -- no re-ranking, CPU only, seconds.

Run:  python scripts/diagnose_standard_metric.py --raw data/raw --runs experiments/runs
Metrics are our own (tested equal to pytrec_eval, incl. ties). Paper reference value: BM25 average standard score 13.2.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from structir.datasets.followir import _qrels
from structir.evaluation.ir_metrics import average_precision, ndcg_at_k

TASKS = ("robust04", "core17", "news21")
PRIMARY = {"robust04": "AP", "core17": "AP", "news21": "nDCG@5"}
PAPER_AVG = 13.2


def parse_trec(path: Path) -> dict[str, dict[str, float]]:
    runs: dict[str, dict[str, float]] = {}
    for line in path.read_text().splitlines():
        q, _, d, _, s, _ = line.split(" ")
        runs.setdefault(q, {})[d] = float(s)
    return runs


def metric_matrix(runs: dict, qrels_og: dict, qrels_ch: dict, pair_ids: list[str]) -> dict:
    """{(ranking_variant, qrels_variant): {metric: mean over pairs x100}}"""
    out = {}
    for rv in ("og", "changed"):
        for qv, qr in (("og", qrels_og), ("changed", qrels_ch)):
            ap = [average_precision(qr[p], runs[f"{p}-{rv}"]) for p in pair_ids]
            n5 = [ndcg_at_k(qr[p], runs[f"{p}-{rv}"], 5) for p in pair_ids]
            n10 = [ndcg_at_k(qr[p], runs[f"{p}-{rv}"], 10) for p in pair_ids]
            m = lambda xs: 100 * sum(xs) / len(xs)  # noqa: E731
            out[(rv, qv)] = {"AP": m(ap), "nDCG@5": m(n5), "nDCG@10": m(n10)}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--runs", default="experiments/runs")
    ap.add_argument("--method", default="B2_bm25_query_plus_instruction_official")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    per_task = {}
    for t in TASKS:
        run_dir = Path(a.runs) / f"baseline_{t}_{a.method}_seed{a.seed}"
        base = Path(a.raw) / "eval_mteb1.7.27" / t
        runs = parse_trec(run_dir / "predictions.trec")
        og, ch = _qrels(base / "qrels_og" / "test.jsonl"), _qrels(base / "qrels_changed" / "test.jsonl")
        pairs = sorted(og)
        per_task[t] = metric_matrix(runs, og, ch, pairs)
        print(f"\n[{t}]  (rows: ranking from instruction variant; cols: qrels used)   primary={PRIMARY[t]}")
        for (rv, qv), m in per_task[t].items():
            tag = "  <- what we report" if (rv, qv) == ("og", "og") else ("  <- what MTEB-1.7.27 would report as 'og' (swapped loader)" if (rv, qv) == ("og", "changed") else "")
            print(f"  rank={rv:8s} qrels={qv:8s} AP={m['AP']:6.2f}  nDCG@5={m['nDCG@5']:6.2f}  nDCG@10={m['nDCG@10']:6.2f}{tag}")
    print(f"\nAVERAGE of the paper's primary metric over the 3 tasks (paper BM25 reference = {PAPER_AVG}):")
    for key in per_task["robust04"]:
        avg = sum(per_task[t][key][PRIMARY[t]] for t in TASKS) / 3
        print(f"  rank={key[0]:8s} qrels={key[1]:8s} -> {avg:6.2f}   (gap to paper: {avg - PAPER_AVG:+.2f})")


if __name__ == "__main__":
    main()
