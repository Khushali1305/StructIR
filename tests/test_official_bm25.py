import ast
import json
import os
import random
import string
from pathlib import Path

import pytest

pytest.importorskip("rank_bm25")
pytest.importorskip("nltk")
from rank_bm25 import BM25Okapi  # noqa: E402
from nltk.stem import PorterStemmer  # noqa: E402

from structir.datasets.followir import load_followir_v1  # noqa: E402
from structir.pipeline import evaluate  # noqa: E402
from structir.retrieval.official_bm25 import OfficialBM25  # noqa: E402

OFFICIAL = Path(os.environ.get("FOLLOWIR_REPO", "/home/claude/FollowIR")) / "models" / "bm25" / "evaluate_bm25.py"
STOP = {"the", "a", "an", "of", "and", "to", "in", "is", "are", "for", "on", "with", "that", "this"}
WORDS = "solar wind energy policy Subsidy adoption, countries (developed) rural; vehicle crash-worthiness testing the of and".split()


def official_class():
    """Build a class holding the OFFICIAL `clean` and `predict` methods, extracted verbatim from the cloned repo."""
    src = OFFICIAL.read_text()
    cls = next(n for n in ast.parse(src).body if isinstance(n, ast.ClassDef) and n.name == "BM25Reranker")
    methods = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name in ("clean", "predict")]
    ns = {"stemmer": PorterStemmer(), "stop_words": STOP, "string": string, "BM25Okapi": BM25Okapi}
    body = "class Official:\n" + "\n".join("    " + ast.get_source_segment(src, m) for m in methods)
    out: dict = {}
    exec(compile(body, str(OFFICIAL), "exec"), ns, out)
    return out["Official"]()


@pytest.mark.skipif(not OFFICIAL.exists(), reason="official FollowIR clone not available")
def test_replica_equals_official_methods(capsys):
    off = official_class()
    mine = OfficialBM25(stop_words=STOP)
    rnd = random.Random(0)
    docs = [" ".join(rnd.choices(WORDS, k=rnd.randint(4, 15))) for _ in range(30)]
    q, ins = "Solar adoption in rural countries", "Documents about developed countries only are not relevant."
    for s in docs[:5] + [q, ins, "  Mixed-CASE, punctuation! (x) "]:
        assert mine.clean(s) == off.clean(s)
    got = mine.scores(q, ins, docs)
    ref = off.predict([(q, d, ins) for d in docs])
    assert got == pytest.approx(ref, abs=1e-12)


def jl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\n")


def mock_v1(root: Path) -> Path:
    f = root / "mock_task"
    docs = {"d1": "solar subsidy adoption rural villages", "d2": "wind farms in developed countries only",
            "d3": "policy white paper solar installations census", "d4": "solar adoption survey rural households",
            "d5": "gas pipelines economics", "d6": "solar policy effects measured adoption districts"}
    jl(f / "corpus.jsonl", [{"_id": k, "title": "T", "text": v} for k, v in docs.items()])
    jl(f / "queries.jsonl", [{"_id": "q1", "text": "solar adoption", "instruction_og": "Relevant documents report solar adoption.",
                              "instruction_changed": "Relevant documents report solar adoption. Policy papers are not relevant.",
                              "keywords": "", "short_query": ""}])
    og = {"d1": 1, "d2": 0, "d3": 1, "d4": 2, "d5": 0, "d6": 1}
    ch = {**og, "d3": 0, "d6": 0}
    for n, q in (("qrels_og", og), ("qrels_changed", ch)):
        jl(f / n / "test.jsonl", [{"query-id": "q1", "corpus-id": d, "score": float(s)} for d, s in q.items()])
    jl(f / "top_ranked.jsonl", [{"qid": "q1", "pid": d} for d in docs])
    return f


def test_loader_and_baselines_on_mock_layout(tmp_path):
    ds = load_followir_v1(mock_v1(tmp_path))
    t = ds.topics[0]
    assert t.changed_docs == ["d3", "d6"] and t.qrels_og["d4"] == 2 and t.qrels_changed["d3"] == 0  # not swapped, grades kept
    assert ds.corpus["d1"] == "T solar subsidy adoption rural villages"
    bm = OfficialBM25(stop_words=STOP)
    def run(use_instr):
        out = {}
        for v in ("og", "changed"):
            sc = bm.scores(t.query, t.instruction(v) if use_instr else None, [ds.corpus[d] for d in t.pool])
            out[t.run_id(v)] = dict(zip(t.pool, sc))
        return out
    b0, b2 = evaluate(ds, run(False)), evaluate(ds, run(True))
    assert b0["p_mrr"] == 0.0                      # ignoring the edit => identical rankings
    assert b2["p_mrr"] == b2["p_mrr"] and -1 <= b2["p_mrr"] <= 1
    assert 0 < b0["map_og"] <= 1 and b0["n_changed_instances"] == 2


def test_paper_protocol_score_is_original_ranking_on_changed_qrels(tmp_path):
    from structir.evaluation.ir_metrics import average_precision, ndcg_at_k
    ds = load_followir_v1(mock_v1(tmp_path))
    t = ds.topics[0]
    og_run = {"d3": 9.0, "d6": 8.0, "d1": 3.0, "d4": 2.0, "d2": 1.0, "d5": 0.5}   # changed docs d3, d6 ranked first
    runs = {t.run_id("og"): og_run, t.run_id("changed"): {d: 0.0 for d in t.pool}}
    m = evaluate(ds, runs)
    assert m["map_og_on_changed_qrels"] == average_precision(t.qrels("changed"), og_run)
    assert m["ndcg5_og_on_changed_qrels"] == ndcg_at_k(t.qrels("changed"), og_run, 5)
    assert m["map_og"] > m["map_og_on_changed_qrels"]       # corrected score differs from the paper-protocol score
