"""E0: lexical evidence for atoms (CPU, deterministic). A WEAK baseline judge, not semantic evidence.

For an atom, take its content stems: lowercase word tokens, minus NLTK English stopwords, minus instruction-cue words
("documents", "mention", "relevant", ...), Porter-stemmed. Coverage = share of those stems that occur in the passage.
  coverage >= THRESHOLD  -> Tri.TRUE     (the condition's content is present in the passage)
  otherwise              -> Tri.UNKNOWN  (absence of words is NOT evidence of violation; README §5.3/§6.2)
An atom with no content stems is always UNKNOWN. E0 never emits FALSE.

Known weakness (by design of the baseline): a passage that mentions an excluded concept only to dismiss it still counts
as TRUE, which is exactly the "negative keyword filter" behaviour README §2 warns about. The LLM judge (E2) exists to
measure how much that matters. THRESHOLD is fixed a priori (docs/evaluation_protocol.md §6), not tuned.
"""
from __future__ import annotations

import re
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

from structir.schemas.ast import Tri

THRESHOLD = 0.5
EVIDENCE_VERSION = "lexical_e0_v1"
_TOKEN = re.compile(r"[a-z0-9]+(?:[-'][a-z0-9]+)*")
CUE_WORDS = """document documents article articles passage passages text texts result results information info reference references
referencing refer refers referring mention mentions mentioning mentioned discuss discusses discussing discussion discussions
relevant irrelevant pertinent related relating relate regarding concerning concern about any also include includes including
included contain contains containing report reports reporting describe describes describing specific specifically directly
explicitly topic topics material materials details detail data focus thing things anything something""".split()


class LexicalJudge:
    def __init__(self, stop_words: Iterable[str] | None = None, threshold: float = THRESHOLD):
        from nltk.stem import PorterStemmer
        if stop_words is None:
            from nltk.corpus import stopwords
            stop_words = stopwords.words("english")
        self.stop = set(stop_words)
        self.threshold = threshold
        stem = PorterStemmer().stem
        self._stem = lru_cache(maxsize=None)(stem)
        self.cue = {self._stem(w) for w in CUE_WORDS} | set(CUE_WORDS)

    def stems(self, text: str) -> set[str]:
        return {self._stem(t) for t in _TOKEN.findall(text.lower()) if t not in self.stop}

    def atom_stems(self, quote: str) -> set[str]:
        return {s for s in self.stems(quote) if s not in self.cue}

    def label(self, atom_stems: set[str], passage_stems: set[str]) -> Tri:
        if not atom_stems:
            return Tri.UNKNOWN
        cov = len(atom_stems & passage_stems) / len(atom_stems)
        return Tri.TRUE if cov >= self.threshold else Tri.UNKNOWN

    def label_pool(self, atoms: Sequence[tuple[str, str]], passage_stems: Mapping[str, set[str]]) -> dict[str, dict[str, Tri]]:
        a_st = [(aid, self.atom_stems(q)) for aid, q in atoms]
        return {d: {aid: self.label(st, ps) for aid, st in a_st} for d, ps in passage_stems.items()}
