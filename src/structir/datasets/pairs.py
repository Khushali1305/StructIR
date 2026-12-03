"""Pair-preserving data model (README §3, §4.3, §7.1). Original/edited instructions are NEVER flattened
into independent queries: they live in one PairedTopic, share pair_id, and share splits.

`changed_docs` follows the official MTEB definition (audited): docs whose grade differs between the
original and changed qrels ("create_qrel_diff" in mteb 1.7.27 - note the official name says
'newly irrelevant' but the test is any difference).
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Mapping, Sequence

from structir.utils.hashing import normalize_for_dedup, sha256_text

VARIANTS = ("og", "changed")


class PairIntegrityError(ValueError):
    pass


@dataclass(frozen=True)
class PairedTopic:
    pair_id: str
    query: str
    instruction_og: str
    instruction_changed: str
    qrels_og: Mapping[str, int]
    qrels_changed: Mapping[str, int]
    pool: tuple[str, ...]            # fixed candidate/rerank pool (doc ids), shared by BOTH variants

    def instruction(self, variant: str) -> str:
        return {"og": self.instruction_og, "changed": self.instruction_changed}[variant]

    def qrels(self, variant: str) -> Mapping[str, int]:
        return {"og": self.qrels_og, "changed": self.qrels_changed}[variant]

    def run_id(self, variant: str) -> str:
        return f"{self.pair_id}-{variant}"

    @property
    def changed_docs(self) -> list[str]:
        return sorted(d for d in self.qrels_og if self.qrels_changed.get(d) != self.qrels_og[d])


@dataclass(frozen=True)
class PairedDataset:
    name: str
    corpus: Mapping[str, str]
    topics: tuple[PairedTopic, ...]
    provenance: Mapping[str, str] = field(default_factory=dict)

    def topic(self, pair_id: str) -> PairedTopic:
        for t in self.topics:
            if t.pair_id == pair_id:
                return t
        raise KeyError(pair_id)


def validate_dataset(ds: PairedDataset) -> None:
    ids = [t.pair_id for t in ds.topics]
    if len(ids) != len(set(ids)):
        raise PairIntegrityError("duplicate pair_id")
    for t in ds.topics:
        if t.instruction_og == t.instruction_changed:
            raise PairIntegrityError(f"{t.pair_id}: original and changed instructions are identical")
        if set(t.qrels_og) != set(t.qrels_changed):
            # official loader indexes changed_qrels[qid][doc] and would KeyError
            raise PairIntegrityError(f"{t.pair_id}: qrels_og and qrels_changed cover different docs")
        missing = [d for d in t.pool if d not in ds.corpus]
        if missing:
            raise PairIntegrityError(f"{t.pair_id}: pool docs missing from corpus: {missing}")
        if len(set(t.pool)) != len(t.pool):
            raise PairIntegrityError(f"{t.pair_id}: duplicate docs in pool")
        outside = [d for d in t.qrels_og if d not in t.pool]
        if outside:
            raise PairIntegrityError(f"{t.pair_id}: judged docs outside pool (recall ceiling): {outside}")
        if not t.changed_docs:
            raise PairIntegrityError(f"{t.pair_id}: no changed judgments, p-MRR undefined")


def grouped_folds(ds: PairedDataset, n_folds: int, seed: int) -> list[list[str]]:
    """Topic-grouped folds: all variants of a pair_id are in the same fold (README §4.3)."""
    ids = sorted(t.pair_id for t in ds.topics)
    random.Random(seed).shuffle(ids)
    folds: list[list[str]] = [[] for _ in range(n_folds)]
    for i, pid in enumerate(ids):
        folds[i % n_folds].append(pid)
    return folds


def assert_no_pair_leak(train_ids: Sequence[str], test_ids: Sequence[str]) -> None:
    both = set(train_ids) & set(test_ids)
    if both:
        raise PairIntegrityError(f"pair_ids in both train and test: {sorted(both)}")


def assert_no_text_overlap(train_texts: Sequence[str], test_texts: Sequence[str]) -> None:
    """Exact (normalised) duplicate check. Near-duplicate detection is NOT implemented yet."""
    train_h = {sha256_text(normalize_for_dedup(t)) for t in train_texts}
    clash = [t for t in test_texts if sha256_text(normalize_for_dedup(t)) in train_h]
    if clash:
        raise PairIntegrityError(f"{len(clash)} test texts also appear in train (exact match)")
