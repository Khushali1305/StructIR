"""P0: deterministic cue/template parser (README §5.4). A SMOKE-TEST BASELINE, not a reliable parser.

It recognises exactly four sentence templates (see PATTERNS); every other sentence is recorded under
`ambiguities` and NOTHING is invented for it. Output is always `machine_proposed`.
Sentence splitting is on '.' only (no abbreviation handling) -- a known limitation.
"""
from __future__ import annotations

import re
from typing import Mapping

from structir.schemas import ast as A
from structir.schemas.need import InformationNeed
from structir.utils.hashing import normalize_for_dedup, sha256_text

_F = re.IGNORECASE
PATTERNS = [
    ("exception", re.compile(r"(?P<subj>.+?) (?:are|is) not relevant unless (?:they|it) (?:also )?(?P<exc>.+)", _F)),
    ("only_if", re.compile(r"(?P<a>.+?) (?:are|is) relevant only if (?:they|it) (?P<b>.+)", _F)),
    ("must_not", re.compile(r"(?P<x>.+?) (?:are|is) not relevant", _F)),
    ("must", re.compile(r"Relevant documents (?P<m>.+)", _F)),
]


def _atom(instruction: str, start: int, end: int) -> A.Atom:
    quote = instruction[start:end]
    return A.Atom("p0_" + sha256_text(normalize_for_dedup(quote))[:8], quote, start, end, quote)


def parse_rule_based(instruction: str, topic: str, source: Mapping[str, str] | None = None) -> InformationNeed:
    must, must_not, cond, amb = [], [], [], []
    for m_sent in re.finditer(r"[^.]+\.", instruction):
        s0 = m_sent.start() + (len(m_sent.group()) - len(m_sent.group().lstrip()))
        sent = m_sent.group().strip()[:-1]  # drop the final '.'
        for kind, pat in PATTERNS:
            m = pat.fullmatch(sent)
            if not m:
                continue
            g = lambda name: _atom(instruction, s0 + m.start(name), s0 + m.end(name))  # noqa: E731
            if kind == "exception":
                cond.append(A.Exception_(A.Not(g("subj")), g("exc")))
            elif kind == "only_if":
                cond.append(A.OnlyIf(g("a"), g("b")))
            elif kind == "must_not":
                must_not.append(g("x"))
            else:
                must.append(g("m"))
            break
        else:
            amb.append(sent)
    return InformationNeed(topic=topic, must=tuple(must), must_not=tuple(must_not), conditional=tuple(cond),
                           ambiguities=tuple(amb), source=dict(source or {}), annotation_status="machine_proposed")
