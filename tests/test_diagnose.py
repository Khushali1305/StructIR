import importlib.util
from pathlib import Path

from structir.datasets.followir import _qrels, load_followir_v1
from structir.pipeline import evaluate, write_run
from structir.retrieval.official_bm25 import OfficialBM25

from test_official_bm25 import STOP, mock_v1

SPEC = importlib.util.spec_from_file_location("diag", Path(__file__).resolve().parents[1] / "scripts" / "diagnose_standard_metric.py")
D = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(D)


def test_saved_run_roundtrip_matches_in_memory_metrics(tmp_path):
    folder = mock_v1(tmp_path)
    ds = load_followir_v1(folder)
    t = ds.topics[0]
    bm = OfficialBM25(stop_words=STOP)
    runs = {t.run_id(v): dict(zip(t.pool, bm.scores(t.query, t.instruction(v), [ds.corpus[d] for d in t.pool]))) for v in ("og", "changed")}
    met = evaluate(ds, runs)
    write_run(tmp_path / "r", ds, "B2", {}, runs, {}, met, 0, Path(__file__).resolve().parents[1])
    saved = D.parse_trec(tmp_path / "r" / "predictions.trec")
    og, ch = _qrels(folder / "qrels_og" / "test.jsonl"), _qrels(folder / "qrels_changed" / "test.jsonl")
    mat = D.metric_matrix(saved, og, ch, ["q1"])
    assert abs(mat[("og", "og")]["AP"] - 100 * met["map_og"]) < 1e-6          # round-trip through the .trec file is lossless
    assert abs(mat[("og", "og")]["nDCG@5"] - 100 * met["ndcg5_og"]) < 1e-6


def test_qrels_variant_changes_scores_when_changed_docs_are_ranked_high(tmp_path):
    folder = mock_v1(tmp_path)
    og, ch = _qrels(folder / "qrels_og" / "test.jsonl"), _qrels(folder / "qrels_changed" / "test.jsonl")
    # d3 and d6 are the changed docs (relevant in og, grade 0 in changed); rank them first
    run = {"q1-og": {"d3": 9.0, "d6": 8.0, "d1": 3.0, "d4": 2.0, "d2": 1.0, "d5": 0.5}, "q1-changed": {"d1": 1.0}}
    mat = D.metric_matrix(run, og, ch, ["q1"])
    assert mat[("og", "og")]["AP"] > mat[("og", "changed")]["AP"]            # scoring vs the wrong qrels lowers it
    assert mat[("og", "og")]["nDCG@5"] > mat[("og", "changed")]["nDCG@5"]
