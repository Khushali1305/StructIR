import dataclasses

import pytest

from structir.datasets import synthetic as syn
from structir.datasets.pairs import (PairIntegrityError, PairedDataset, assert_no_pair_leak,
                                     assert_no_text_overlap, grouped_folds, validate_dataset)
from structir.evaluation.ir_metrics import average_precision
from structir.pipeline import rank_topic
from structir.reranking.transparent import Weights


def ds():
    return syn.build_dataset()


def test_dataset_valid_and_changed_docs():
    d = ds()
    validate_dataset(d)
    assert d.topic("syn-001").changed_docs == ["s1-d4", "s1-d5"]
    assert d.topic("syn-002").changed_docs == ["s2-e4", "s2-e8"]


def test_original_edited_same_group():
    d = ds()
    for t in d.topics:
        assert t.run_id("og").rsplit("-", 1)[0] == t.run_id("changed").rsplit("-", 1)[0] == t.pair_id
    folds = grouped_folds(d, 2, seed=0)
    flat = [p for f in folds for p in f]
    assert sorted(flat) == sorted(t.pair_id for t in d.topics)      # each pair in exactly one fold
    assert grouped_folds(d, 2, seed=0) == folds                      # deterministic
    with pytest.raises(PairIntegrityError):
        assert_no_pair_leak(["syn-001"], ["syn-001", "syn-002"])


def test_qrel_variant_alignment():
    t = ds().topic("syn-001")
    assert t.qrels("og") is t.qrels_og and t.qrels("changed") is t.qrels_changed
    run = {d: float(i) for i, d in enumerate(sorted(t.pool))}
    # same ranking scored against the right vs swapped qrels must differ (alignment matters)
    assert average_precision(t.qrels("og"), run) != average_precision(t.qrels("changed"), run)
    assert {d for d in t.pool if t.qrels_og[d] != t.qrels_changed[d]} == set(t.changed_docs)
    # edits only narrow relevance (FollowIR protocol): nothing becomes newly relevant
    assert all(t.qrels_changed[d] <= t.qrels_og[d] for d in t.pool)


def test_integrity_violations_are_caught():
    d = ds()
    t = d.topics[0]
    cases = {
        "identical instructions": dataclasses.replace(t, instruction_changed=t.instruction_og),
        "qrels different docs": dataclasses.replace(t, qrels_changed={k: v for k, v in list(t.qrels_changed.items())[:-1]}),
        "judged outside pool": dataclasses.replace(t, pool=t.pool[:-1]),
        "no changed docs": dataclasses.replace(t, qrels_changed=dict(t.qrels_og)),
    }
    for name, bad in cases.items():
        with pytest.raises(PairIntegrityError):
            validate_dataset(PairedDataset("x", d.corpus, (bad,)))
        _ = name
    with pytest.raises(PairIntegrityError):
        validate_dataset(PairedDataset("x", d.corpus, (t, t)))      # duplicate pair_id


def test_no_eval_leakage():
    with pytest.raises(PairIntegrityError):
        assert_no_text_overlap(["Foo  bar"], ["foo bar", "other"])   # normalised exact match
    assert_no_text_overlap(["a"], ["b"])
    # rankings must not depend on qrels: perturb qrels, rankings stay identical
    d = ds()
    t = d.topics[0]
    t2 = dataclasses.replace(t, qrels_og={k: 1 - v for k, v in t.qrels_og.items()},
                             qrels_changed={k: 1 - v for k, v in t.qrels_changed.items()})
    for m in ("B0_bm25_query", "B2_bm25_query_plus_instruction", "A4_full"):
        for v in ("og", "changed"):
            assert rank_topic(t, v, d.corpus, m, Weights(), 0.0)[0] == rank_topic(t2, v, d.corpus, m, Weights(), 0.0)[0]
