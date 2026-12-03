"""Tests the inspection script on a tiny MOCK in the downloaded layout. Schemas are those read from the MTEB
sources; real-data schemas are unverified until the script is run on the real download."""
import importlib.util
import json
from pathlib import Path

import pandas as pd
import pytest

pytest.importorskip("pyarrow")
SPEC = importlib.util.spec_from_file_location("inspect_followir", Path(__file__).resolve().parents[1] / "scripts" / "inspect_followir.py")
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def jl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")


def build(root: Path, swap=False):
    v1 = root / "eval_mteb1.7.27" / "robust04"
    docs = ["d1", "d2", "d3", "d4"]
    jl(v1 / "corpus.jsonl", [{"_id": d, "title": "", "text": "x"} for d in docs])
    jl(v1 / "queries.jsonl", [{"_id": "q1", "text": "t", "instruction_og": "A.", "instruction_changed": "A. B.", "keywords": "", "short_query": ""}])
    og = {"d1": 1, "d2": 1, "d3": 0, "d4": 1}
    ch = {"d1": 1, "d2": 0, "d3": 0, "d4": 0}
    if swap:
        og, ch = ch, og
    for name, q in (("qrels_og", og), ("qrels_changed", ch)):
        jl(v1 / name / "test.jsonl", [{"query-id": "q1", "corpus-id": d, "score": s} for d, s in q.items()])
    jl(v1 / "top_ranked.jsonl", [{"qid": "q1", "pid": d} for d in docs])
    v2 = root / "eval_mteb2.26.23" / "robust04"
    for sub, df in {
        "qrels": pd.DataFrame([{"query-id": f"q1-{v}", "corpus-id": d, "score": s} for v, q in (("og", og), ("changed", ch)) for d, s in q.items()]),
        "qrel_diff": pd.DataFrame([{"query-id": "q1", "corpus-ids": ["d2", "d4"]}]),
        "top_ranked": pd.DataFrame([{"query-id": "q1-og", "corpus-ids": docs}]),
    }.items():
        (v2 / sub).mkdir(parents=True, exist_ok=True)
        df.to_parquet(v2 / sub / "x-00000-of-00001.parquet")
    return v1, v2


def test_v1_and_v2_inspection(tmp_path):
    v1, v2 = build(tmp_path)
    r1 = M.inspect_v1(v1)
    assert r1["qrels"]["same_key_set"] and r1["qrels"]["relevant_og"] == 3 and r1["qrels"]["relevant_changed"] == 1
    assert r1["changed_docs"]["total"] == 2 and r1["changed_docs"]["narrowing_og_rel_to_changed_nonrel"] == 2
    assert r1["changed_docs"]["widening_og_nonrel_to_changed_rel"] == 0 and r1["flags"] == []
    assert r1["top_ranked"]["frac_changed_docs_in_pool"] == 1.0 and r1["corpus"]["frac_pool_ids_in_corpus"] == 1.0
    r2 = M.inspect_v2(v2)
    assert r2["qrel_diff_pairs"] == 2 and r2["relevant_by_variant_suffix"] == {"og": 3, "changed": 1}
    assert r2["_diff_pairs"] == set(r1["_diff"])
    assert r2["has_instruction_config"] is False


def test_swapped_labels_are_flagged(tmp_path):
    v1, _ = build(tmp_path, swap=True)
    r1 = M.inspect_v1(v1)
    assert any("label swap" in f for f in r1["flags"]) and any("become relevant" in f for f in r1["flags"])


def test_compare_qrels_sources_detects_tsv_jsonl_disagreement(tmp_path):
    spec = importlib.util.spec_from_file_location("cmp", Path(__file__).resolve().parents[1] / "scripts" / "compare_qrels_sources.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    v1, v2 = build(tmp_path)
    # make the TSV copy of the changed qrels disagree with the JSONL copy (as seen for News21)
    (v1 / "qrels_changed").mkdir(exist_ok=True)
    (v1 / "qrels_changed" / "test.tsv").write_text("query-id\tcorpus-id\tscore\n" + "".join(f"q1\t{d}\t{s}\n" for d, s in {"d1": 1, "d2": 1, "d3": 0, "d4": 0}.items()))
    tsv, js = mod.load_tsv(v1 / "qrels_changed" / "test.tsv"), mod.load_jsonl(v1 / "qrels_changed" / "test.jsonl")
    c = mod.compare(tsv, js)
    assert c["score_mismatches"] == 1 and c["example_query_ids"] == ["q1"] and c["top_transitions_a_to_b"][0][0] == [1.0, 0.0]
    assert mod.rel(tsv) == 2 and mod.rel(js) == 1
    assert mod.rel(mod.load_v2(v2)["changed"]) == 1
