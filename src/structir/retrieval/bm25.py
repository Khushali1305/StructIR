"""Minimal deterministic Okapi BM25 over a small fixed pool (smoke test only; not a Pyserini replacement)."""
from __future__ import annotations

import math
import re
from collections import Counter
from typing import Mapping

_TOK = re.compile(r"[a-z0-9]+")
_STOP = frozenset("a an and are as at be by for from in is it of on or that the to was were with they their".split())


def tokenize(text: str) -> list[str]:
    return [t for t in _TOK.findall(text.lower()) if t not in _STOP]


def bm25_scores(query: str, docs: Mapping[str, str], k1: float = 1.2, b: float = 0.75) -> dict[str, float]:
    """IDF is computed over the supplied pool only (document-level stats of a tiny pool)."""
    toks = {d: tokenize(t) for d, t in docs.items()}
    n = len(toks)
    avgdl = sum(len(v) for v in toks.values()) / max(n, 1)
    df: Counter = Counter()
    for v in toks.values():
        df.update(set(v))
    q_terms = tokenize(query)
    out: dict[str, float] = {}
    for d, v in toks.items():
        tf = Counter(v)
        s = 0.0
        for q in q_terms:
            if tf[q] == 0:
                continue
            idf = math.log(1 + (n - df[q] + 0.5) / (df[q] + 0.5))
            s += idf * tf[q] * (k1 + 1) / (tf[q] + k1 * (1 - b + b * len(v) / avgdl))
        out[d] = s
    return out
