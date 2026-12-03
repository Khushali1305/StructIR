"""Tests for the real-data StructIR path: P0+ cue parser, E0 lexical evidence, local LLM client, bootstrap, runner end to end."""
from __future__ import annotations

import importlib.util
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import numpy as np
import pytest

from structir.parsing.cue_parser import parse_cues
from structir.schemas.ast import Tri
from structir.schemas.validation import validate_need

REPO = Path(__file__).resolve().parents[1]
STOP = ["a", "an", "the", "of", "to", "and", "or", "in", "on", "are", "is", "be", "that", "any", "about", "with"]


def _load_script(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def quotes(need, role):
    return [a.evidence_quote for a in getattr(need, role)]


@pytest.mark.parametrize("text,role,expected", [
    ("Exclude any references of minibar.", "must_not", ["any references of minibar"]),
    ("Omit documents referring to the year 1980.", "must_not", ["documents referring to the year 1980"]),
    ("Documents that discuss long-covid or the flu are irrelevant.", "must_not", ["Documents that discuss long-covid", "the flu"]),
    ("If the document discusses a potential animal origin, please ignore the document.", "must_not", ["a potential animal origin"]),
    ("Discussions of the treatment are also relevant, excluding drugs.", "must_not", ["drugs"]),
    ("To be relevant, it must directly discuss Ireland.", "must", ["Ireland"]),
    ("Only documents related to plant-based products are relevant.", "must", ["documents related to plant-based products"]),
])
def test_cue_parser_examples(text, role, expected):
    need = parse_cues(text, "q")
    validate_need(need, text)                      # every atom is an exact span
    assert quotes(need, role) == expected


def test_cue_parser_negated_exclusion_becomes_requirement():
    need = parse_cues("Exclude any documents not mentioning images.", "q")
    assert quotes(need, "must") == ["images"] and quotes(need, "must_not") == []


def test_cue_parser_does_not_invent_and_keeps_exception_direction():
    t = "Tell me about solar power. Reviews are not relevant unless they also report new measurements."
    need = parse_cues(t, "q")
    assert need.must == () and need.must_not == ()
    assert len(need.conditional) == 1 and need.ambiguities == ("Tell me about solar power",)


def test_lexical_judge_never_false_and_ignores_cue_words():
    from structir.evidence.lexical import LexicalJudge
    j = LexicalJudge(stop_words=STOP)
    assert j.atom_stems("any references of minibar") == {"minibar"}
    p = j.stems("The minibar at the hotel was closed.")
    assert j.label(j.atom_stems("any references of minibar"), p) is Tri.TRUE
    assert j.label(j.atom_stems("documents about Georgetown"), p) is Tri.UNKNOWN   # absence is not violation
    assert j.label(set(), p) is Tri.UNKNOWN


def test_openai_compat_client_against_stub_server():
    from structir.llm.client import LLMError, OpenAICompatClient
    seen = {}

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.update(body)
            if body["messages"][0]["content"] == "fail":
                self.send_response(400); self.end_headers(); return
            out = json.dumps({"choices": [{"message": {"content": "ok:" + body["model"]}}]}).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(out)

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        c = OpenAICompatClient("tiny", base_url=f"http://127.0.0.1:{srv.server_port}/v1", sleep=lambda s: None)
        assert c.complete("hi", max_tokens=5) == "ok:tiny"
        assert seen["temperature"] == 0.0 and seen["max_tokens"] == 5
        with pytest.raises(LLMError):
            c.complete("fail")
    finally:
        srv.shutdown()


def test_paired_bootstrap_shares_resamples():
    rs = _load_script("run_structir", "scripts/run_structir.py")
    a = np.array([0.1, 0.2, 0.3, 0.4])
    out = rs.bootstrap({"A4_full": a, "A0_topic": a.copy(), "B2_bm25_query_plus_instruction": a - 0.1}, 2000, 0)
    assert out["diffs"]["C2"]["lo"] == out["diffs"]["C2"]["hi"] == 0.0         # identical methods => zero-width difference
    assert out["diffs"]["C1"]["mean"] == pytest.approx(0.1) and out["diffs"]["C1"]["lo"] == pytest.approx(0.1)
    m, lo, hi = out["methods"]["A4_full"]
    assert lo <= m <= hi


def test_runner_end_to_end_on_mock_layout(tmp_path, monkeypatch):
    from tests.test_official_bm25 import mock_v1
    raw = tmp_path / "raw"
    task_dir = mock_v1(raw / "eval_mteb1.7.27")
    task_dir.rename(raw / "eval_mteb1.7.27" / "news21")
    import structir.retrieval.official_bm25 as ob
    import structir.evidence.lexical as lx
    monkeypatch.setattr(ob, "default_stopwords", lambda: set(STOP))
    orig = lx.LexicalJudge.__init__
    monkeypatch.setattr(lx.LexicalJudge, "__init__", lambda self, stop_words=None, threshold=lx.THRESHOLD: orig(self, STOP, threshold))
    rs = _load_script("run_structir", "scripts/run_structir.py")
    argv = ["run_structir.py", "--raw", str(raw), "--tasks", "news21", "--tag", "t", "--n-boot", "200",
            "--out", str(tmp_path / "runs"), "--report-dir", str(tmp_path / "rep"), "--bm25-cache", str(tmp_path / "c"),
            "--dump-structure", str(tmp_path / "s.jsonl")]
    monkeypatch.setattr(sys, "argv", argv)
    assert rs.main() == 0
    rep = json.loads((tmp_path / "rep" / "structir_t.json").read_text())["tasks"]["news21"]
    pm = {m: v[0] for m, v in rep["bootstrap_p_mrr"]["methods"].items()}
    assert pm["B0_bm25_query"] == 0.0 and pm["A0_topic"] == 0.0           # ignore the edit => p-MRR exactly 0
    assert pm["A2_topic_must_not"] > 0                                      # "Policy papers are not relevant" pushes d3 down
    assert rep["stats"]["pairs_structure_differs"] == 1
    for m in ("A4_full", "B2_bm25_query_plus_instruction"):
        assert (tmp_path / "runs" / f"structir_news21_{m}_t_seed0" / "manifest.json").exists()
    # the dumped structure plugs back in through --parser file and reproduces the same A4 numbers
    argv2 = argv[:]
    argv2[argv2.index("--tag") + 1] = "t2"
    argv2[argv2.index("--dump-structure"):argv2.index("--dump-structure") + 2] = ["--parser", "file", "--structure", str(tmp_path / "s.jsonl")]
    monkeypatch.setattr(sys, "argv", argv2)
    assert rs.main() == 0
    rep2 = json.loads((tmp_path / "rep" / "structir_t2.json").read_text())["tasks"]["news21"]
    assert rep2["bootstrap_p_mrr"]["methods"]["A4_full"] == rep["bootstrap_p_mrr"]["methods"]["A4_full"]


def test_p1_parser_accepts_an_instruction_with_no_conditions():
    from structir.llm.client import FakeClient
    from structir.parsing.llm_parser import parse_pair
    c = FakeClient(lambda p: '{"atoms": [], "rules": [], "ambiguities": []}')
    r = parse_pair(c, None, {"pair_id": "x/1", "query": "q", "instruction_changed": "Tell me about solar power."})
    assert r.need is not None and r.need.atoms() == [] and r.need.ambiguities[0].startswith("no_conditions")
