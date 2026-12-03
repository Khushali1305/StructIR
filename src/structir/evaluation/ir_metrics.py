"""AP and nDCG@k (binary/graded relevance, linear gain), cross-checked against pytrec_eval in tests.

FollowIR's primary standard metrics are MAP (Robust04, Core17) and nDCG@5 (News21) (paper §3.1).
Which cutoff the MTEB `main`/reported MAP corresponds to has NOT been verified here (see audit);
this module computes untruncated AP over the supplied ranking. Ties: (score, doc_id) descending,
matching trec_eval's docno tie-break convention (verified only against pytrec_eval in tests).
"""
from __future__ import annotations

import math
from typing import Mapping


def _ranked(run: Mapping[str, float]) -> list[str]:
    return [d for d, _ in sorted(run.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)]


def average_precision(qrels: Mapping[str, int], run: Mapping[str, float]) -> float:
    rel = {d for d, g in qrels.items() if g > 0}
    if not rel:
        return 0.0
    hits, total = 0, 0.0
    for i, d in enumerate(_ranked(run), start=1):
        if d in rel:
            hits += 1
            total += hits / i
    return total / len(rel)


def ndcg_at_k(qrels: Mapping[str, int], run: Mapping[str, float], k: int) -> float:
    ranked = _ranked(run)[:k]
    dcg = sum(max(qrels.get(d, 0), 0) / math.log2(i + 1) for i, d in enumerate(ranked, start=1))
    ideal = sorted((g for g in qrels.values() if g > 0), reverse=True)[:k]
    idcg = sum(g / math.log2(i + 1) for i, g in enumerate(ideal, start=1))
    return dcg / idcg if idcg > 0 else 0.0


def mean_over_queries(fn, qrels_by_q, run_by_q) -> float:
    vals = [fn(qrels_by_q[q], run_by_q[q]) for q in qrels_by_q]
    return sum(vals) / len(vals) if vals else float("nan")
