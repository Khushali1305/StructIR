"""B0/B2 BM25 baselines on the official FollowIR rerank pools (real data; CPU only, no model downloads).

  B0  query only                       (our ablation; ignores the edit => p-MRR is exactly 0 by construction)
  B2  query + instruction              (== the official FollowIR BM25 reranker, models/bm25/evaluate_bm25.py)

Run:  pip install rank_bm25 nltk pandas pyarrow ; python -c "import nltk; nltk.download('stopwords')"
      python scripts/run_baselines.py --raw data/raw --tasks robust04 core17 news21

Metrics: standard metric on the ORIGINAL instruction vs ORIGINAL qrels (MAP for Robust04/Core17, nDCG@5 for News21,
paper section 3.1) and p-MRR. Ties are ranked by (score, doc_id) descending [MTEB 2.x rule] and, for comparison,
by pool-file order [stand-in for the 1.7.27 insertion-order rule]; BM25 gives many exact 0.0 ties.
Two standard scores are printed. "paper-protocol" = ORIGINAL-instruction ranking scored against the CHANGED qrels; for BM25
this equals the paper's Table 2 standard column on all three datasets (audit section 12). "corrected" = original ranking vs
ORIGINAL qrels, the score the paper text describes. Paper BM25 reference (x100): see PAPER_BM25 below.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PRIMARY = {"robust04": "map_og", "core17": "map_og", "news21": "ndcg5_og"}
# FollowIR paper (arXiv v3) Table 2, BM25 row, x100: (standard score, p-MRR). Standard = MAP (Robust04, Core17) / nDCG@5 (News21).
PAPER_BM25 = {"robust04": (12.1, -3.1), "core17": (8.1, -1.1), "news21": (19.3, -2.1)}
PAPER_BM25_AVG = {"standard_x100": 13.2, "p_mrr_x100": -2.1}
PRIMARY_CQ = {"robust04": "map_og_on_changed_qrels", "core17": "map_og_on_changed_qrels", "news21": "ndcg5_og_on_changed_qrels"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--tasks", nargs="+", default=["robust04", "core17", "news21"], choices=list(PRIMARY))
    ap.add_argument("--out", default="experiments/runs")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()

    from importlib import metadata
    from structir.datasets.followir import load_followir_v1
    from structir.pipeline import evaluate, write_run
    from structir.retrieval.official_bm25 import OfficialBM25
    from structir.utils.hashing import sha256_json

    bm = OfficialBM25()
    summary: dict = {}
    for task in a.tasks:
        ds = load_followir_v1(Path(a.raw) / "eval_mteb1.7.27" / task, task)
        print(f"\n[{task}] pairs={len(ds.topics)} pool={len(ds.topics[0].pool)} changed_instances={sum(len(t.changed_docs) for t in ds.topics)}", flush=True)
        for method, use_instr in (("B0_bm25_query", False), ("B2_bm25_query_plus_instruction_official", True)):
            runs = {}
            for t in ds.topics:
                passages = [ds.corpus[d] for d in t.pool]
                for v in ("og", "changed"):
                    sc = bm.scores(t.query, t.instruction(v) if use_instr else None, passages)
                    runs[t.run_id(v)] = dict(zip(t.pool, sc))        # insertion order == pool file order
            met = evaluate(ds, runs, "doc_id_desc")
            met["p_mrr_insertion_tiebreak"] = evaluate(ds, runs, "insertion")["p_mrr"]
            met["primary_metric"] = PRIMARY[task]
            extra = {"dataset_hash": sha256_json(json.loads(ds.provenance["file_sha256"])), "qrels_source": "v1 jsonl",
                     "package_versions_extra": {k: _v(k) for k in ("rank_bm25", "nltk")},
                     "bm25": "rank_bm25.BM25Okapi defaults; official cleaning (see retrieval/official_bm25.py)",
                     "note": "Per-variant metrics other than the original are supplementary (not comparable across qrels)."}
            write_run(Path(a.out) / f"baseline_{task}_{method}_seed{a.seed}", ds, method, {"task": task, "method": method, "seed": a.seed},
                      runs, {}, met, a.seed, REPO, warning="BASELINE on official pool. Not yet cross-checked against the paper's per-dataset numbers.",
                      extra_manifest=extra)
            summary[(task, method)] = met
            print(f"  {method:42s} corrected {PRIMARY[task]}={met[PRIMARY[task]]*100:6.2f} | paper-protocol={met[PRIMARY_CQ[task]]*100:6.2f}  p-MRR={met['p_mrr']*100:+6.2f} (insertion tie-break: {met['p_mrr_insertion_tiebreak']*100:+6.2f})", flush=True)
            if method.startswith("B2"):
                ps, pp = PAPER_BM25[task]
                ok_s = abs(met[PRIMARY_CQ[task]] * 100 - ps) <= 0.06
                ok_p = abs(met["p_mrr"] * 100 - pp) <= 0.06
                print(f"      paper BM25: standard={ps}  p-MRR={pp}   -> paper-protocol score within rounding: {'YES' if ok_s else 'NO'}; p-MRR within rounding: {'YES' if ok_p else 'NO'}", flush=True)
    if len(a.tasks) == 3:
        for method in ("B0_bm25_query", "B2_bm25_query_plus_instruction_official"):
            std = sum(summary[(t, method)][PRIMARY[t]] for t in a.tasks) / 3 * 100
            std_cq = sum(summary[(t, method)][PRIMARY_CQ[t]] for t in a.tasks) / 3 * 100
            pm = sum(summary[(t, method)]["p_mrr"] for t in a.tasks) / 3 * 100
            print(f"\nAVG {method}: corrected standard={std:.1f}  paper-protocol standard={std_cq:.1f}  p-MRR={pm:+.1f}")
        print(f"paper BM25 avg (reference): {PAPER_BM25_AVG}")
    return 0


def _v(name: str):
    from importlib import metadata
    try:
        return metadata.version(name)
    except Exception:
        return None


if __name__ == "__main__":
    sys.exit(main())
