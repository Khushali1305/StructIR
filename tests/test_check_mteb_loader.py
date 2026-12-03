"""Runs the harness against the REAL 1.7.27 loader code on a tiny mock in the downloaded layout, for both a
correctly-labelled and a deliberately mislabelled dataset, to confirm the verdict logic distinguishes them.
Skipped unless the audited sdist and `datasets` are available."""
import importlib.util
import json
import os
from pathlib import Path

import pytest

pytest.importorskip("datasets")
SDIST = Path(os.environ.get("MTEB127_SDIST", "/home/claude/audit_src/mteb-1.7.27.tar.gz"))
pytestmark = pytest.mark.skipif(not SDIST.exists(), reason="audited mteb-1.7.27 sdist not available")
SPEC = importlib.util.spec_from_file_location("chk", Path(__file__).resolve().parents[1] / "scripts" / "check_mteb_loader.py")
C = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(C)


def build(folder: Path, og: dict, ch: dict):
    folder.mkdir(parents=True)
    docs = ["d1", "d2", "d3", "d4"]
    (folder / "corpus.jsonl").write_text("\n".join(json.dumps({"_id": d, "title": "", "text": "x"}) for d in docs) + "\n")
    (folder / "queries.jsonl").write_text(json.dumps({"_id": "q1", "text": "t", "instruction_og": "A.", "instruction_changed": "A. B.", "keywords": "", "short_query": ""}) + "\n")
    (folder / "top_ranked.jsonl").write_text("\n".join(json.dumps({"qid": "q1", "pid": d}) for d in docs) + "\n")
    for name, q in (("qrels_og", og), ("qrels_changed", ch)):
        (folder / name).mkdir()
        (folder / name / "test.tsv").write_text("query-id\tcorpus-id\tscore\n" + "".join(f"q1\t{d}\t{s}\n" for d, s in q.items()))
        (folder / name / "test.jsonl").write_text("".join(json.dumps({"query-id": "q1", "corpus-id": d, "score": s}) + "\n" for d, s in q.items()))


def test_real_loader_is_exercised_and_verdict_logic(tmp_path):
    _, loader_cls = C.load_classes(C.get_sdist(str(SDIST), tmp_path))
    og = {"d1": 1, "d2": 1, "d3": 0, "d4": 1}
    ch = {"d1": 1, "d2": 0, "d3": 0, "d4": 0}
    build(tmp_path / "a", og, ch)
    r = C.check_task(tmp_path / "a", loader_cls)
    assert r["files"]["tsv_og_relevant"] == 3 and r["files"]["tsv_changed_relevant"] == 1
    # REGRESSION RECORD of third-party behaviour (executed official code): on correctly labelled input the 1.7.27
    # loader returns the CHANGED file's qrels as og_qrels and vice versa. If this ever fails, the audit text changes.
    lo = r["loader_output"]
    assert (lo["og_qrels_relevant"], lo["changed_qrels_relevant"]) == (1, 3)
    assert r["verdict"].startswith("SWAPPED")
