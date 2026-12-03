import json
from pathlib import Path

import pytest

from structir.datasets import synthetic as syn
from structir.datasets.pairs import validate_dataset
from structir.pipeline import METHODS, evaluate, run_method, write_run
from structir.reranking.transparent import Weights
from structir.schemas import ast as A
from structir.schemas.ast import Tri

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def ds():
    d = syn.build_dataset()
    validate_dataset(d)
    return d


def test_synthetic_gold_is_internally_consistent(ds):
    """Gold structure + hand evidence must reproduce the hand-authored qrels (else the fixture is wrong).
    Docs whose evidence yields UNKNOWN are excluded here and asserted UNKNOWN instead."""
    for t in ds.topics:
        for v in ("og", "changed"):
            need = syn.gold_need(t.pair_id, v)
            for d in t.pool:
                overall = need.overall(syn.EVIDENCE[d])
                if overall is Tri.UNKNOWN:
                    assert d in ("s1-d8", "s2-e7")
                else:
                    assert (overall is Tri.TRUE) == (t.qrels(v)[d] > 0), (t.pair_id, v, d, overall)


@pytest.mark.parametrize("method", list(METHODS))
def test_every_method_ranks_full_pool_for_both_variants(ds, method):
    runs, _ = run_method(ds, method)
    assert set(runs) == {t.run_id(v) for t in ds.topics for v in ("og", "changed")}
    for t in ds.topics:
        for v in ("og", "changed"):
            assert set(runs[t.run_id(v)]) == set(t.pool)


def test_methods_that_ignore_the_edit_have_zero_p_mrr(ds):
    for m in ("B0_bm25_query", "A0_topic"):
        runs, _ = run_method(ds, m)
        assert evaluate(ds, runs)["p_mrr"] == 0.0      # identical rankings => no response to the edit


def test_polarity_direction_not_inverted(ds):
    """Under oracle evidence, a doc that violates a MUST_NOT must score below a clean, otherwise-similar doc."""
    runs, _ = run_method(ds, "A2_topic_must_not")
    r = runs["syn-001-og"]
    assert r["s1-d2"] < r["s1-d1"]          # exclusively-developed doc penalised
    assert r["s1-d7"] > r["s1-d2"]          # merely MENTIONING the phrase is not penalised like a violation


def test_changed_docs_do_not_move_up_under_full_structure(ds):
    runs, _ = run_method(ds, "A4_full")
    res = evaluate(ds, runs)
    assert all(d["p_mrr"] >= 0 for d in res["_details"])


def test_fallback_to_full_instruction_baseline_on_invalid_structure(ds, monkeypatch):
    bad = syn.gold_need("syn-001", "og")
    tampered = A.Atom("a_emp", "x", 0, 5, "NOT THE SPAN")
    monkeypatch.setattr(syn, "gold_need", lambda pid, v: type(bad)(topic=bad.topic, must=(tampered,),
                                                                    annotation_status="synthetic_gold"))
    runs, traces = run_method(ds, "A4_full")
    b2, _ = run_method(ds, "B2_bm25_query_plus_instruction")
    assert runs == b2 and all("fallback" in t for t in traces.values())


def test_run_artifact_contract_and_determinism(ds, tmp_path):
    out = {}
    for tag in ("one", "two"):
        runs, traces = run_method(ds, "A4_full", Weights(), 0.0)
        met = evaluate(ds, runs)
        d = tmp_path / tag / "smoke_A4_full_seed0"
        write_run(d, ds, "A4_full", {"seed": 0}, runs, traces, met, 0, REPO)
        out[tag] = d
    for name in ("config_resolved.yaml", "manifest.json", "predictions.trec", "metrics.json", "per_topic.jsonl",
                 "parser_outputs.jsonl", "constraint_evidence.jsonl", "errors.log"):
        assert (out["one"] / name).exists(), name
    for name in ("predictions.trec", "metrics.json", "per_topic.jsonl", "parser_outputs.jsonl", "constraint_evidence.jsonl"):
        assert (out["one"] / name).read_bytes() == (out["two"] / name).read_bytes(), name
    man = json.loads((out["one"] / "manifest.json").read_text())
    for k in ("git_sha", "seed", "dataset_hash", "candidate_pool_hash", "metric_impl", "WARNING", "package_versions"):
        assert k in man
    assert "SYNTHETIC" in man["WARNING"]
    lines = (out["one"] / "predictions.trec").read_text().strip().splitlines()
    assert len(lines) == len(ds.topics) * 2 * 8 and lines[0].startswith("syn-001-changed Q0 ")
    with pytest.raises(FileExistsError):
        write_run(out["one"], ds, "A4_full", {}, runs, traces, met, 0, REPO)   # never overwrite silently


def test_crashed_write_leaves_no_blocking_run_dir(ds, tmp_path):
    runs, traces = run_method(ds, "A4_full", Weights(), 0.0)
    met = evaluate(ds, runs)
    target = tmp_path / "run_x"
    broken = {k: v for k, v in met.items() if k != "_per_topic"}      # forces a KeyError mid-write
    with pytest.raises(KeyError):
        write_run(target, ds, "A4_full", {"seed": 0}, runs, traces, broken, 0, REPO)
    assert not target.exists()                                         # nothing that looks like a finished run
    write_run(target, ds, "A4_full", {"seed": 0}, runs, traces, met, 0, REPO)   # rerun works (stale .partial cleaned)
    assert (target / "metrics.json").exists() and not (tmp_path / "run_x.partial").exists()
