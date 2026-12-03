import json
import math
import random
from pathlib import Path

import pytest

from structir.evaluation.ir_metrics import average_precision, ndcg_at_k
from structir.evaluation.pmrr import get_rank, p_mrr, rank_score

FIX = json.loads((Path(__file__).parent / "fixtures" / "pmrr_official_fixture.json").read_text())


def _run(case, tie_break):
    return p_mrr(case["og"], case["new"], case["changed"], tie_break)["p_mrr"]


@pytest.mark.parametrize("case", FIX["cases"], ids=lambda c: c["name"])
def test_metric_fixture_matches_official_code(case):
    """Fixture values were produced by EXECUTING official MTEB code (see fixture provenance)."""
    assert _run(case, "insertion") == pytest.approx(case["expected_v1_7_27"], abs=1e-12)
    assert _run(case, "doc_id_desc") == pytest.approx(case["expected_v2_26_23"], abs=1e-12)


def test_official_versions_disagree_on_ties():
    """Documents the 1.7.27 vs 2.x tie-break discrepancy found in the audit."""
    diffs = [c["name"] for c in FIX["cases"] if abs(c["expected_v1_7_27"] - c["expected_v2_26_23"]) > 1e-9]
    assert diffs, "expected at least one fixture case where the official versions differ"
    assert "provenance" in FIX and FIX["provenance"]["mteb_1.7.27_sha256"]


def test_rank_score_properties():
    assert rank_score(3, 3) == 0.0
    assert rank_score(1, 4) == pytest.approx(0.75)    # moved down: positive (correct response)
    assert rank_score(4, 1) == pytest.approx(-0.75)   # moved up: negative
    assert rank_score(1, 2) > rank_score(99, 100) > 0 # top ranks weigh more (paper desideratum)
    for o in range(1, 30):
        for n in range(1, 30):
            assert -1 <= rank_score(o, n) < 1


def test_p_mrr_macro_average_and_skips():
    og = {"q1": {"a": 3, "b": 2, "c": 1}, "q2": {"a": 3, "b": 2, "c": 1}, "q3": {"a": 1}}
    new = {"q1": {"a": 1, "b": 2, "c": 3}, "q2": {"a": 3, "b": 2, "c": 1}, "q3": {"a": 1}}
    res = p_mrr(og, new, {"q1": ["a", "b"], "q2": ["a"], "q3": []})
    # q1: a 1->3 => 1-1/3 ; b 2->2 => 0 ; mean of the two docs, THEN mean over queries
    assert res["per_query"]["q1"] == pytest.approx(((1 - 1 / 3) + 0) / 2)
    assert res["per_query"]["q2"] == 0.0
    assert res["p_mrr"] == pytest.approx((res["per_query"]["q1"] + 0.0) / 2)
    assert res["skipped_queries"] == ["q3"] and res["n_queries"] == 2 and res["n_instances"] == 3


def test_tie_break_and_missing_doc_rank():
    run = {"b": 1.0, "a": 1.0, "c": 0.5}
    assert get_rank(run, "b", "insertion")[0] == 1 and get_rank(run, "a", "insertion")[0] == 2
    assert get_rank(run, "b", "doc_id_desc")[0] == 1 and get_rank(run, "a", "doc_id_desc")[0] == 2
    run2 = {"a": 1.0, "b": 1.0}
    assert get_rank(run2, "a", "insertion")[0] == 1 and get_rank(run2, "a", "doc_id_desc")[0] == 2
    assert get_rank(run, "zzz") == (4, 0.0)
    with pytest.raises(ValueError):
        get_rank(run, "a", "bogus")


def test_ap_ndcg_match_pytrec_eval():
    pytrec = pytest.importorskip("pytrec_eval")
    rnd = random.Random(1)
    qrels, runs = {}, {}
    for q in range(6):
        docs = [f"d{i}" for i in range(15)]
        qrels[f"q{q}"] = {d: rnd.choice([0, 0, 1, 2]) for d in docs}
        # integer scores => deliberate ties; trec_eval breaks ties by docno descending
        runs[f"q{q}"] = {d: float(rnd.randint(0, 4)) for d in docs}
    ev = pytrec.RelevanceEvaluator(qrels, {"map", "ndcg_cut"})
    ref = ev.evaluate(runs)
    for q in qrels:
        assert average_precision(qrels[q], runs[q]) == pytest.approx(ref[q]["map"], abs=1e-9)
        assert ndcg_at_k(qrels[q], runs[q], 5) == pytest.approx(ref[q]["ndcg_cut_5"], abs=1e-9)
