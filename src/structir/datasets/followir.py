"""Loader for the downloaded FollowIR v1 layout (data/raw/eval_mteb1.7.27/<task>/) -> PairedDataset.

Reads the .jsonl qrels, NOT the .tsv and NOT through MTEB 1.7.27's loader, because
  (a) MTEB 1.7.27's loader swaps original/changed qrels (audit section 7), and
  (b) for News21 the .tsv changed qrels disagree with the .jsonl/v2 ones (audit section 7, 11).
Qrels keep their graded values (Robust04/Core17: 0-2, News21: 0,2,4,8,16); relevant means grade > 0.
Passage text = title + " " + text (as MTEB 1.7.27 builds rerank inputs). Pool = top_ranked.jsonl, file order.
"""
from __future__ import annotations

import json
from pathlib import Path

from structir.datasets.pairs import PairedDataset, PairedTopic, validate_dataset
from structir.utils.hashing import sha256_file


def _jsonl(path: Path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def _qrels(path: Path) -> dict[str, dict[str, int]]:
    out: dict[str, dict[str, int]] = {}
    for r in _jsonl(path):
        out.setdefault(str(r["query-id"]), {})[str(r["corpus-id"])] = int(float(r["score"]))
    return out


def load_followir_v1(folder: str | Path, name: str | None = None) -> PairedDataset:
    folder = Path(folder)
    og, ch = _qrels(folder / "qrels_og" / "test.jsonl"), _qrels(folder / "qrels_changed" / "test.jsonl")
    pools: dict[str, list[str]] = {}
    for r in _jsonl(folder / "top_ranked.jsonl"):
        pools.setdefault(str(r["qid"]), []).append(str(r["pid"]))
    needed = {d for p in pools.values() for d in p}
    corpus: dict[str, str] = {}
    for r in _jsonl(folder / "corpus.jsonl"):
        i = str(r["_id"])
        if i in needed:
            corpus[i] = ((r.get("title") or "") + " " + (r.get("text") or "")).strip()
    topics = []
    for q in _jsonl(folder / "queries.jsonl"):
        qid = str(q["_id"])
        topics.append(PairedTopic(qid, q["text"], q["instruction_og"], q["instruction_changed"],
                                  og[qid], ch[qid], tuple(pools[qid])))
    files = {p: sha256_file(folder / p) for p in
             ("queries.jsonl", "top_ranked.jsonl", "corpus.jsonl", "qrels_og/test.jsonl", "qrels_changed/test.jsonl")}
    ds = PairedDataset(name or folder.name, corpus, tuple(topics),
                       {"source": str(folder), "qrels": "jsonl (authoritative; see audit)", "file_sha256": json.dumps(files, sort_keys=True)})
    validate_dataset(ds)
    return ds
