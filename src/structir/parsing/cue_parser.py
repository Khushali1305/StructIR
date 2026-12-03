"""P0+: deterministic cue-lexicon parser. A wider rule baseline than P0 (`rule_based.py`), still NOT semantically reliable.

DISCLOSURE (docs/evaluation_protocol.md §6): these cue patterns were written after reading the instruction TEXTS of the
FollowIR test pairs (never qrels, never metrics). That is test-set exposure. Report P0+ results with that caveat.

What it does
  * splits the instruction into clauses on . ! ? ; and newlines
  * matches each clause against an ordered cue list (first match wins); every atom is an exact span of the instruction
  * an exclusion phrase listing several things ("X, Y or Z are irrelevant") becomes one MUST_NOT atom per item
    (annotation guideline §2: separate exclusions are separate atoms)
  * inline exclusions ("..., excluding X", "but not X", "without mentioning X") add MUST_NOT atoms in any clause
  * clauses with no cue go to `ambiguities`; nothing is invented for them
Output is always `machine_proposed`.
"""
from __future__ import annotations

import re
from typing import Mapping

from structir.schemas import ast as A
from structir.schemas.need import InformationNeed
from structir.utils.hashing import normalize_for_dedup, sha256_text

_F = re.IGNORECASE
_DOC = r"(?:the |a |any )?(?:document|article|passage|text|result)s?"
_EXCL_VERB = (r"(?:exclude|omit|disregard|ignore|remove|avoid|do not (?:return|include|want)|don'?t (?:return|include|want)"
              r"|please do not (?:return|include))")
_VERDICT_NEG = r"(?:irrelevant|not relevant|not pertinent|not related|not of interest|not wanted|not useful)"
_REQ_VERB = (r"(?:include|mention|contain|discuss|describe|reference|cite|indicate|identify|report|provide|quote|be about"
             r"|deal with|concern|specify|refer to|reference)")

# (kind, pattern). kind decides the role; group names: x = exclusion, m = requirement, subj/exc, a/b.
CLAUSE_PATTERNS = [
    ("exception", re.compile(rf"^(?P<subj>.+?) (?:are|is) {_VERDICT_NEG} unless (?:the document|the article|they|it) (?:also )?(?P<exc>.+)$", _F)),
    ("only_if", re.compile(r"^(?P<a>.+?) (?:are|is) relevant only if (?:they|it) (?P<b>.+)$", _F)),
    ("must_not", re.compile(rf"^(?:please,? )?(?:also,? )?(?:you should |we should )?{_EXCL_VERB}\s+(?P<x>.+)$", _F)),
    ("must_not", re.compile(rf"^if {_DOC} (?:discuss(?:es)?|mentions?|is about|refers? to|contains?) (?P<x>.+?),? (?:then )?(?:please )?(?:ignore|exclude|disregard|discard)\b.*$", _F)),
    ("must_not", re.compile(rf"^(?:also )?{_VERDICT_NEG} (?:are|is) (?P<x>.+)$", _F)),
    ("must_not", re.compile(r"^I(?:'m| am) not interested (?:in|with) (?P<x>.+)$", _F)),
    ("must_not", re.compile(rf"^(?P<x>.+?) (?:are|is) (?:also )?(?:extra )?{_VERDICT_NEG}\b.*$", _F)),
    ("must_not", re.compile(r"^(?P<x>.+?) should (?:also )?be (?:excluded|ignored|disregarded|omitted)\b.*$", _F)),
    ("must_not_inner", re.compile(rf"\b(?:must|should|can|do|does)\s*(?:not|n't) {_REQ_VERB}\s+(?P<x>.+)$", _F)),
    ("must_inner", re.compile(rf"\b(?:must|should|has to|have to|needs? to)\s+(?:also\s+)?(?:directly\s+|specifically\s+|explicitly\s+)?{_REQ_VERB}\s+(?P<m>.+)$", _F)),
    ("must", re.compile(r"^only (?P<m>.+?) (?:are|is) (?:relevant|pertinent)\b.*$", _F)),
    ("must_inner", re.compile(r"\bas long as (?:they|it|the document) (?:also )?(?P<m>.+)$", _F)),
    ("must", re.compile(r"^Relevant documents (?P<m>.+)$", _F)),
]
INLINE_EXCL = re.compile(r"\b(?:excluding|except for|but not|without mentioning(?: anything)?|with no mention of|not specifically)\s+(?P<x>[^,;()]+)", _F)
_LIST_SPLIT = re.compile(r",\s*(?:or\s+|and\s+|nor\s+)?|\s+or\s+|\s+nor\s+", _F)
_TRAIL = " \t\"'.,:;)("
_NEG_OBJ = re.compile(r"^(?:any |all )?(?:documents?|articles?|results?)?\s*(?:that |which )?(?:do |does )?(?:not|n't) "
                      r"(?:mention|mentioning|include|including|discuss|discussing|contain|containing|refer to|referring to|referencing|reference)\s+(?P<y>.+)$", _F)


def _clauses(text: str):
    for m in re.finditer(r"[^.!?;\n]+", text):
        s, e = m.start(), m.end()
        while s < e and text[s] in " \t\"'":
            s += 1
        while e > s and text[e - 1] in _TRAIL:
            e -= 1
        if e - s >= 3:
            yield s, e


def _trim(text: str, s: int, e: int) -> tuple[int, int]:
    while s < e and text[s] in _TRAIL:
        s += 1
    while e > s and text[e - 1] in _TRAIL:
        e -= 1
    return s, e


def _atom(text: str, s: int, e: int) -> A.Atom | None:
    s, e = _trim(text, s, e)
    if e - s < 2:
        return None
    q = text[s:e]
    return A.Atom("pp_" + sha256_text(normalize_for_dedup(q))[:8], q, s, e, q)


def _split_list(text: str, s: int, e: int) -> list[A.Atom]:
    out, pos = [], s
    seg = text[s:e]
    for m in _LIST_SPLIT.finditer(seg):
        a = _atom(text, pos, s + m.start())
        if a:
            out.append(a)
        pos = s + m.end()
    a = _atom(text, pos, e)
    if a:
        out.append(a)
    return out


def parse_cues(instruction: str, topic: str, source: Mapping[str, str] | None = None) -> InformationNeed:
    must: list = []
    must_not: list = []
    cond: list = []
    amb: list = []
    seen: set[str] = set()

    def add(lst, rule):
        key = repr(rule)
        if key not in seen:
            seen.add(key)
            lst.append(rule)

    for cs, ce in _clauses(instruction):
        clause = instruction[cs:ce]
        inline = list(INLINE_EXCL.finditer(clause))
        cut = inline[0].start() if inline else len(clause)  # requirement spans stop before an inline exclusion
        matched = False
        for kind, pat in CLAUSE_PATTERNS:
            m = pat.search(clause) if kind.endswith("_inner") else pat.fullmatch(clause)
            if not m:
                continue
            g = lambda name, stop=len(clause): (cs + m.start(name), cs + min(m.end(name), max(stop, m.start(name))))  # noqa: E731
            if kind == "exception":
                a1, a2 = _atom(instruction, *g("subj")), _atom(instruction, *g("exc"))
                if a1 and a2:
                    add(cond, A.Exception_(A.Not(a1), a2))
            elif kind == "only_if":
                a1, a2 = _atom(instruction, *g("a")), _atom(instruction, *g("b"))
                if a1 and a2:
                    add(cond, A.OnlyIf(a1, a2))
            elif kind.startswith("must_not"):
                for a in _split_list(instruction, *g("x", cut if m.start("x") < cut else len(clause))):
                    nm = _NEG_OBJ.match(a.evidence_quote)
                    if nm:  # "exclude documents NOT mentioning Y" is a requirement on Y, not an exclusion (polarity)
                        b = _atom(instruction, a.start_char + nm.start("y"), a.start_char + nm.end("y"))
                        if b:
                            add(must, b)
                    else:
                        add(must_not, a)
            else:
                a = _atom(instruction, *g("m", cut))
                if a:
                    add(must, a)
            matched = True
            break
        for im in inline:
            for a in _split_list(instruction, cs + im.start("x"), cs + im.end("x")):
                add(must_not, a)
            matched = True
        if not matched:
            amb.append(clause)
    return InformationNeed(topic=topic, must=tuple(must), must_not=tuple(must_not), conditional=tuple(cond),
                           ambiguities=tuple(amb), source=dict(source or {}), annotation_status="machine_proposed")
