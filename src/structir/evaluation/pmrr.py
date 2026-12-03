"""p-MRR (FollowIR, Weller et al. 2025, Eq. 1), independently re-implemented.

Source of truth: official MTEB code (audited in docs/reproduction_audit.md).
  * mteb==1.7.27  mteb/evaluation/evaluators/utils.py :: evaluate_change / rank_score / get_rank_from_dict
  * mteb==2.26.23 mteb/_evaluators/retrieval_metrics.py :: calculate_pmrr / rank_score / get_rank_from_dict

Known discrepancy between those versions: rank of tied scores.
  1.7.27 -> stable sort on score only (ties keep dict insertion order)   => tie_break="insertion"
  2.x    -> sort on (score, doc_id) descending                            => tie_break="doc_id_desc"
Both are exposed; callers must record which one they used. Default is the current 2.x rule because
it is deterministic. A document absent from a run gets rank len(run)+1 (as in official code).

Macro-average: mean over changed docs within a query, then mean over queries (paper §3.1).
"""
from __future__ import annotations

from typing import Mapping, Sequence

TIE_BREAKS = ("insertion", "doc_id_desc")


def get_rank(run: Mapping[str, float], doc_id: str, tie_break: str = "doc_id_desc") -> tuple[int, float]:
    if tie_break == "insertion":
        ordered = sorted(run.items(), key=lambda kv: kv[1], reverse=True)  # stable
    elif tie_break == "doc_id_desc":
        ordered = sorted(run.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
    else:
        raise ValueError(f"tie_break must be one of {TIE_BREAKS}")
    for i, (d, s) in enumerate(ordered):
        if d == doc_id:
            return i + 1, s
    return len(ordered) + 1, 0.0


def rank_score(og_rank: int, new_rank: int) -> float:
    """Per-document p-MRR in [-1, 1]. Positive = changed (now non-relevant) doc moved DOWN."""
    if og_rank >= new_rank:
        return (1.0 / og_rank) / (1.0 / new_rank) - 1.0
    return 1.0 - (1.0 / new_rank) / (1.0 / og_rank)


def p_mrr(
    run_og: Mapping[str, Mapping[str, float]],
    run_changed: Mapping[str, Mapping[str, float]],
    changed_docs: Mapping[str, Sequence[str]],
    tie_break: str = "doc_id_desc",
) -> dict:
    """Macro-averaged p-MRR over queries. Runs are keyed by BASE pair/query id (no -og/-changed suffix).

    Queries with an empty changed-doc list are skipped (they contribute no instances), and the
    skipped ids are reported so a silent denominator change is visible.
    """
    per_query: dict[str, float] = {}
    details: list[dict] = []
    skipped: list[str] = []
    for qid, docs in changed_docs.items():
        if not docs:
            skipped.append(qid)
            continue
        vals = []
        for d in docs:
            og_rank, og_score = get_rank(run_og[qid], d, tie_break)
            new_rank, new_score = get_rank(run_changed[qid], d, tie_break)
            s = rank_score(og_rank, new_rank)
            vals.append(s)
            details.append({"qid": qid, "doc_id": d, "og_rank": og_rank, "new_rank": new_rank,
                            "og_score": og_score, "new_score": new_score, "p_mrr": s})
        per_query[qid] = sum(vals) / len(vals)
    overall = sum(per_query.values()) / len(per_query) if per_query else float("nan")
    return {"p_mrr": overall, "per_query": per_query, "details": details,
            "n_queries": len(per_query), "n_instances": len(details),
            "skipped_queries": skipped, "tie_break": tie_break}
