"""Replica of the official FollowIR BM25 reranker (FollowIR repo @61ad33e, models/bm25/evaluate_bm25.py).

Official behaviour reproduced here (verified by reading that file; equivalence to the extracted official
methods is tested in tests/test_official_bm25.py):
  * a NEW rank_bm25.BM25Okapi index is built per query over ONLY that query's pool passages (so IDF is
    computed over the ~1000-passage pool, not the full collection);
  * text cleaning: lowercase -> split(" ") -> drop NLTK English stopwords -> Porter-stem -> join ->
    strip string.punctuation characters (note: stemming happens BEFORE punctuation removal);
  * query string = clean(query) + " " + clean(instruction); the instruction is appended for BOTH variants;
  * BM25Okapi defaults (k1=1.5, b=0.75, epsilon=0.25), whatever rank_bm25 version is installed (recorded in manifests).
`instruction=None` gives the query-only ablation (our B0; not in the paper).
"""
from __future__ import annotations

import string
from typing import Iterable, Sequence

from rank_bm25 import BM25Okapi


def default_stopwords() -> set[str]:
    from nltk.corpus import stopwords  # needs: python -c "import nltk; nltk.download('stopwords')"
    return set(stopwords.words("english"))


class OfficialBM25:
    def __init__(self, stop_words: Iterable[str] | None = None):
        from nltk.stem import PorterStemmer
        self.stemmer = PorterStemmer()
        self.stop_words = set(stop_words) if stop_words is not None else default_stopwords()

    def clean(self, s: str) -> str:
        s = s.lower()
        s = " ".join([self.stemmer.stem(w) for w in s.split(" ") if w not in self.stop_words])
        s = s.translate(str.maketrans("", "", string.punctuation))
        return s.strip()

    def scores(self, query: str, instruction: str | None, passages: Sequence[str]) -> list[float]:
        tokenized_corpus = [[t for t in self.clean(p).split(" ") if t] for p in passages]
        bm25 = BM25Okapi(tokenized_corpus)
        q = self.clean(query)
        if instruction is not None:
            q = (q + " " + self.clean(instruction.strip())).strip()
        return bm25.get_scores([t for t in q.split(" ") if t]).tolist()
