"""95% bootstrap CIs for baseline run folders (e.g. the GPU baselines B1/B1b/B3), same procedure as run_structir.py:
percentile bootstrap over pairs, 10,000 resamples, seed 0 (docs/evaluation_protocol.md §5). Reads per_topic.jsonl.
Added 2026-12-03; it computes only intervals for already-finished runs and changes no score.

  python scripts/baseline_ci.py experiments/runs/baseline_news21_B1_dense_query_seed0 ...
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

PRIMARY = {"robust04": "ap_og", "core17": "ap_og", "news21": "ndcg5_og"}  # MAP / MAP / nDCG@5, corrected


def ci(v: np.ndarray, n_boot: int = 10000, seed: int = 0) -> tuple[float, float, float]:
    idx = np.random.default_rng(seed).integers(0, len(v), size=(n_boot, len(v)))
    bs = v[idx].mean(axis=1)
    return float(v.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def main() -> int:
    print("| run | pairs | p-MRR | 95% CI | standard (corrected) | 95% CI |")
    print("|---|---:|---:|---|---:|---|")
    for d in sys.argv[1:]:
        rows = [json.loads(x) for x in open(Path(d) / "per_topic.jsonl", encoding="utf-8") if x.strip()]
        task = Path(d).name.split("_")[1]
        pm = ci(np.array([r["p_mrr"] for r in rows]) * 100)
        st = ci(np.array([r[PRIMARY[task]] for r in rows]) * 100)
        print(f"| {Path(d).name} | {len(rows)} | {pm[0]:+.2f} | [{pm[1]:+.2f}, {pm[2]:+.2f}] | {st[0]:.2f} | [{st[1]:.2f}, {st[2]:.2f}] |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
