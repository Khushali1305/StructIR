import json
import urllib.error

import pytest

from structir.annotation.yaml_format import compile_annotation, normalize_ws
from structir.datasets import synthetic as syn
from structir.evidence.llm_judge import build_prompt as judge_prompt, label_passages, parse_labels
from structir.llm.batch import run_prompts
from structir.llm.cache import SqliteCache
from structir.llm.client import AnthropicClient, FakeClient, LLMError
from structir.parsing import llm_parser as P
from structir.schemas.ast import Tri
from structir.schemas.signature import need_signature


def test_every_fewshot_example_compiles_against_its_own_instruction():
    """The prompt may only teach outputs the validator accepts."""
    for i, ex in enumerate(P.FEWSHOT):
        pair = {"pair_id": f"ex/{i}", "query": ex["query"], "instruction_changed": ex["instruction"], "edit_regions": []}
        doc = {"pair_id": pair["pair_id"], "annotator_id": "x", "status": "final", **ex["output"]}
        need, errs, _ = compile_annotation(doc, pair)
        assert errs == [] and need is not None, (i, errs)


def test_prompt_contains_input_and_examples_and_version_is_stable():
    p = P.build_prompt("my query", "My instruction here.")
    assert "QUERY: my query" in p and "INSTRUCTION: My instruction here." in p and "EXAMPLE 3" in p and "<<" not in p
    assert P.prompt_version() == P.prompt_version() and P.prompt_version().startswith("parser_v1:")


def test_parser_roundtrip_repair_and_failure(tmp_path):
    pid = "syn-001"
    pair = {"pair_id": pid, "query": syn.QUERIES[pid], "instruction_changed": syn.INSTR[(pid, "changed")], "edit_regions": []}
    good = P.FEWSHOT[0]["output"]
    ok = FakeClient(lambda prompt: "Sure! " + json.dumps(good))
    r = P.parse_pair(ok, SqliteCache(str(tmp_path / "c.db")), pair, "t")
    assert r.need is not None and not r.repaired
    assert need_signature(r.need) == need_signature(syn.gold_need(pid, "changed"))
    # first answer has an unknown quote, second (after the repair prompt) is correct
    bad = json.loads(json.dumps(good)); bad["atoms"][0]["quote"] = "not in the text"
    seq = iter([json.dumps(bad), json.dumps(good)])
    def responder(prompt):
        if "had these problems" in prompt:
            assert "quote not found" in prompt
        return next(seq)
    r2 = P.parse_pair(FakeClient(responder), None, pair, "t")
    assert r2.need is not None and r2.repaired
    # hopeless model: returns failure object, never raises
    r3 = P.parse_pair(FakeClient(lambda p: "I cannot do that"), None, pair, "t")
    assert r3.need is None and r3.errors
    def boom(prompt):
        raise LLMError("HTTP 400")
    r4 = P.parse_pair(FakeClient(boom), None, pair, "t")
    assert r4.need is None and "llm error" in r4.errors[0]


def test_parse_labels_variants():
    ids = ["c1", "c2", "c3"]
    lab, d = parse_labels('Here: {"c1": "TRUE", "c2": "false", "c3": "unknown"}', ids)
    assert lab == {"c1": Tri.TRUE, "c2": Tri.FALSE, "c3": Tri.UNKNOWN} and d["parsed"]
    lab, d = parse_labels('{"c1": "true", "c3": "maybe"}', ids)
    assert lab["c1"] is Tri.TRUE and lab["c2"] is Tri.UNKNOWN and lab["c3"] is Tri.UNKNOWN and d["missing"] == 1 and d["bad_value"] == 1
    lab, d = parse_labels("no json at all", ids)
    assert all(v is Tri.UNKNOWN for v in lab.values()) and not d["parsed"]      # unparseable is UNKNOWN, never FALSE


def test_label_passages_resumes_from_cache(tmp_path):
    atoms = [("c1", "discuss solar"), ("c2", "from 1990")]
    passages = {"d1": "solar panels everywhere", "d2": "wind turbines", "d3": "solar in 1990"}
    def responder(prompt):
        body = prompt.split("<<<")[1]
        return json.dumps({"c1": "true" if "solar" in body else "false", "c2": "true" if "1990" in body else "unknown"})
    cache = SqliteCache(str(tmp_path / "e.db"))
    c1 = FakeClient(responder)
    lab, st = label_passages(c1, cache, "instr", atoms, passages, workers=3)
    assert c1.calls == 3 and st["cached"] == 0 and st["errors"] == 0
    assert lab["d1"]["c1"] is Tri.TRUE and lab["d2"]["c1"] is Tri.FALSE and lab["d3"]["c2"] is Tri.TRUE and lab["d1"]["c2"] is Tri.UNKNOWN
    c2 = FakeClient(responder)
    lab2, st2 = label_passages(c2, cache, "instr", atoms, passages, workers=3)
    assert c2.calls == 0 and st2["cached"] == 3 and lab2 == lab        # fully resumable
    assert "discuss solar" in judge_prompt("instr", atoms, "p") and "[judge_v1]" in judge_prompt("instr", atoms, "p")


def test_run_prompts_captures_errors_and_aborts_after_threshold():
    def flaky(prompt):
        if prompt == "bad":
            raise LLMError("HTTP 400")
        return "ok"
    res = run_prompts(FakeClient(flaky), ["a", "bad", "b"], None, workers=2)
    assert [r.text for r in res] == ["ok", None, "ok"] and res[1].error == "HTTP 400"
    with pytest.raises(RuntimeError, match="aborting"):
        run_prompts(FakeClient(lambda p: (_ for _ in ()).throw(LLMError("x"))), [str(i) for i in range(10)], None, workers=1, max_errors=2)


class _Resp:
    def __init__(self, payload): self._b = json.dumps(payload).encode()
    def read(self): return self._b
    def __enter__(self): return self
    def __exit__(self, *a): return False


def test_anthropic_client_retries_then_succeeds_and_hides_key(monkeypatch):
    calls = {"n": 0}
    def fake_urlopen(req, timeout=None):
        calls["n"] += 1
        assert req.headers["X-api-key"] == "SECRET" and json.loads(req.data)["model"] == "m"
        if calls["n"] < 3:
            raise urllib.error.HTTPError(req.full_url, 429, "rate", {}, None)
        return _Resp({"content": [{"type": "text", "text": "hello"}], "stop_reason": "end_turn"})
    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    sleeps = []
    c = AnthropicClient("m", api_key="SECRET", sleep=sleeps.append)
    assert c.complete("hi") == "hello" and calls["n"] == 3 and len(sleeps) == 2
    def always_400(req, timeout=None):
        raise urllib.error.HTTPError(req.full_url, 400, "bad", {}, None)
    monkeypatch.setattr("urllib.request.urlopen", always_400)
    with pytest.raises(LLMError) as e:
        c.complete("hi")
    assert "SECRET" not in str(e.value) and "non-retryable" in str(e.value)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(LLMError, match="ANTHROPIC_API_KEY"):
        AnthropicClient("m")


def test_empty_cache_is_still_written(tmp_path):
    """Regression: an EMPTY SqliteCache is falsy (it defines __len__); results must still be cached."""
    cache = SqliteCache(str(tmp_path / "r.db"))
    assert len(cache) == 0 and not cache
    run_prompts(FakeClient(lambda p: "x"), ["p1", "p2"], cache, workers=1)
    assert len(cache) == 2


def _mock_followir(root):
    from test_official_bm25 import mock_v1
    return mock_v1(root)


def test_label_pair_and_cli_dry_runs(tmp_path):
    import subprocess, sys
    from pathlib import Path
    from structir.datasets.followir import load_followir_v1
    from structir.evidence.labeling import label_pair, plan_pair
    from structir.schemas.need import need_to_dict
    from structir.annotation.yaml_format import compile_annotation
    folder = _mock_followir(tmp_path)
    ds = load_followir_v1(folder)
    t = ds.topics[0]
    ins = t.instruction_changed
    doc = {"pair_id": "q1", "annotator_id": "x", "status": "final", "atoms": [
        {"id": "a1", "quote": "report solar adoption", "role": "MUST"}, {"id": "a2", "quote": "Policy papers", "role": "MUST_NOT"}]}
    pair = {"pair_id": "q1", "query": t.query, "instruction_changed": ins, "edit_regions": []}
    need, errs, _ = compile_annotation(doc, pair)
    assert errs == []
    assert len(plan_pair(t, ds.corpus, need)) == len(t.pool)
    client = FakeClient(lambda p: json.dumps({"a1": "true", "a2": "false"}))
    rows, st = label_pair(client, SqliteCache(str(tmp_path / "e.db")), t, ds.corpus, need, workers=2)
    assert len(rows) == len(t.pool) and rows[0]["labels"] == {"a1": "true", "a2": "false"} and st["errors"] == 0
    repo = Path(__file__).resolve().parents[1]
    # parser dry run (no API key needed)
    pairs = tmp_path / "pairs.jsonl"
    pairs.write_text(json.dumps(pair) + "\n")
    r = subprocess.run([sys.executable, str(repo / "scripts" / "run_parser.py"), "--pairs", str(pairs), "--model", "m", "--out", str(tmp_path / "o.jsonl"), "--dry-run"],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "DRY RUN: 1 pairs -> 1 calls" in r.stdout and "INSTRUCTION:" in r.stdout, r.stderr
    # evidence dry run: structure file keyed task/qid, dataset folder name must be the task
    raw = tmp_path / "raw" / "eval_mteb1.7.27"
    raw.mkdir(parents=True)
    (raw / "robust04").symlink_to(folder, target_is_directory=True)
    struct = tmp_path / "s.jsonl"
    struct.write_text(json.dumps({"pair_id": "robust04/q1", "need": need_to_dict(need)}) + "\n")
    r = subprocess.run([sys.executable, str(repo / "scripts" / "label_evidence.py"), "--raw", str(tmp_path / "raw"), "--task", "robust04",
                        "--structure", str(struct), "--model", "m", "--out", str(tmp_path / "ev.jsonl"), "--dry-run"], capture_output=True, text=True)
    assert r.returncode == 0 and f"{len(t.pool)} calls" in r.stdout, (r.stdout, r.stderr)
