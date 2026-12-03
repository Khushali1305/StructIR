"""Run the synthetic end-to-end smoke test. Usage: python scripts/run_smoke.py [--config ...] [--out experiments/runs]"""
from __future__ import annotations

import argparse
from pathlib import Path

import yaml

from structir.datasets.pairs import validate_dataset
from structir.datasets.synthetic import build_dataset
from structir.pipeline import evaluate, run_method, write_run
from structir.reranking.transparent import Weights
from structir.utils.seed import set_seed


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/experiments/smoke.yaml")
    ap.add_argument("--out", default="experiments/runs")
    a = ap.parse_args()
    cfg = yaml.safe_load(Path(a.config).read_text())
    set_seed(cfg["seed"])
    ds = build_dataset()
    validate_dataset(ds)
    repo = Path(__file__).resolve().parents[1]
    print(f"{'method':34s} {'p-MRR':>8s} {'MAP_og':>8s} {'nDCG5_og':>9s}   (SYNTHETIC; plumbing only)")
    for m in cfg["methods"]:
        runs, traces = run_method(ds, m, Weights(**cfg["weights"]), cfg["unknown_value"])
        met = evaluate(ds, runs, cfg["tie_break"])
        write_run(Path(a.out) / f"smoke_{m}_seed{cfg['seed']}", ds, m, {**cfg, "method": m}, runs, traces, met, cfg["seed"], repo)
        print(f"{m:34s} {met['p_mrr']:+8.3f} {met['map_og']:8.3f} {met['ndcg5_og']:9.3f}")


if __name__ == "__main__":
    main()
