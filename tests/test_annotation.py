import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from structir.annotation.agreement import cohen_kappa, compare, iou
from structir.annotation.yaml_format import compile_annotation, edit_kind, edit_regions, normalize_ws
from structir.datasets import synthetic as syn
from structir.schemas.need import need_from_dict, need_to_dict
from structir.schemas.signature import need_signature

REPO = Path(__file__).resolve().parents[1]


def pair(pid="syn-001", variant="changed", **kw):
    og, ch = syn.INSTR[(pid, "og")], syn.INSTR[(pid, variant)]
    return {"pair_id": pid, "query": syn.QUERIES[pid], "instruction_og": og, "instruction_changed": ch,
            "edit_regions": edit_regions(og, ch), **kw}


def doc(pid, atoms, rules=(), **kw):
    return {"pair_id": pid, "annotator_id": "A1", "status": "final", "atoms": atoms, "rules": list(rules), **kw}


YAML_001 = doc("syn-001", [
    {"id": "emp", "quote": "report empirical evidence on renewable energy adoption", "role": "MUST"},
    {"id": "dev", "quote": "Documents concerning exclusively developed countries", "role": "MUST_NOT"},
    {"id": "pol", "quote": "Policy-focused documents", "role": "CONDITION"},
    {"id": "eff", "quote": "report measured effects on adoption", "role": "CONDITION"}],
    [{"type": "ONLY_IF", "subject": "pol", "requirement": "eff"}])
YAML_002 = doc("syn-002", [
    {"id": "meas", "quote": "report measured pollutant concentrations", "role": "MUST"},
    {"id": "rev", "quote": "Literature reviews", "role": "MUST_NOT"},
    {"id": "new", "quote": "report new measurements", "role": "CONDITION"},
    {"id": "ind", "quote": "Studies conducted only indoors", "role": "MUST_NOT"}],
    [{"type": "EXCEPTION", "rule": "rev", "exception": "new"}])


@pytest.mark.parametrize("pid,d", [("syn-001", YAML_001), ("syn-002", YAML_002)])
def test_yaml_compiles_to_the_gold_structure(pid, d):
    need, errs, extras = compile_annotation(d, pair(pid))
    assert errs == [] and need is not None
    assert need_signature(need) == need_signature(syn.gold_need(pid, "changed"))
    assert need.annotation_status == "human_annotated"
    assert need_signature(need_from_dict(need_to_dict(need))) == need_signature(need)


def test_in_edit_flags_mark_atoms_inside_the_added_text():
    _, errs, extras = compile_annotation(YAML_001, pair("syn-001"))
    flags = {a["id"]: a["in_edit"] for a in extras["atoms"]}
    assert flags == {"emp": False, "dev": False, "pol": True, "eff": True}


def test_or_over_must_compiles_to_one_requirement_and_redundant_forms_are_rejected():
    ins = "Programs teaching English or proposals to start them are relevant. Editorials are not relevant."
    p = {"pair_id": "x/1", "query": "q", "instruction_og": ins, "instruction_changed": ins, "edit_regions": []}
    atoms = [{"id": "o", "quote": "Programs teaching English", "role": "MUST"}, {"id": "l", "quote": "proposals to start them", "role": "MUST"},
             {"id": "e", "quote": "Editorials", "role": "MUST_NOT"}]
    d = doc("x/1", atoms, [{"type": "OR", "role": "MUST", "members": ["o", "l"]}])
    need, errs, _ = compile_annotation(d, p)
    assert errs == [] and len(need.must) == 1 and type(need.must[0]).__name__ == "Or" and len(need.must_not) == 1
    # OR over exclusions / AND over requirements equal separate atoms -> rejected with an explanation
    bad_or = doc("x/1", [{"id": "a", "quote": "Programs teaching English", "role": "MUST_NOT"}, {"id": "b", "quote": "Editorials", "role": "MUST_NOT"}],
                 [{"type": "OR", "role": "MUST_NOT", "members": ["a", "b"]}])
    assert any("logically identical" in e for e in compile_annotation(bad_or, p)[1])
    bad_and = doc("x/1", [{"id": "a", "quote": "Programs teaching English", "role": "MUST"}, {"id": "b", "quote": "proposals to start them", "role": "MUST"}],
                  [{"type": "AND", "role": "MUST", "members": ["a", "b"]}])
    assert any("logically identical" in e for e in compile_annotation(bad_and, p)[1])
    # AND over exclusions is meaningful: excluded only if both hold
    good_and = doc("x/1", [{"id": "a", "quote": "Programs teaching English", "role": "MUST_NOT"}, {"id": "b", "quote": "Editorials", "role": "MUST_NOT"}],
                   [{"type": "AND", "role": "MUST_NOT", "members": ["a", "b"]}])
    need2, errs2, _ = compile_annotation(good_and, p)
    assert errs2 == [] and type(need2.must_not[0]).__name__ == "And"


@pytest.mark.parametrize("mutate,needle", [
    (lambda d: d["atoms"][0].update(quote="not in the text"), "quote not found"),
    (lambda d: d["atoms"][0].update(role="PREFER"), "role must be one of"),
    (lambda d: d["rules"][0].update(subject="nope"), "unknown atom id"),
    (lambda d: d["rules"][0].update(subject="emp"), "has role MUST, expected"),
    (lambda d: d["rules"].clear(), "CONDITION but not used"),
    (lambda d: d.update(pair_id="syn-002"), "pair_id mismatch"),
    (lambda d: d["atoms"].append({"id": "emp", "quote": "x", "role": "MUST"}), "duplicate id"),
])
def test_validation_errors_are_specific(mutate, needle):
    d = json.loads(json.dumps(YAML_001))
    mutate(d)
    need, errs, _ = compile_annotation(d, pair("syn-001"))
    assert need is None and any(needle in e for e in errs), errs


def test_ambiguous_quote_requires_nth():
    ins = "Reports are relevant. Reports on cost are not relevant."
    p = {"pair_id": "x/2", "query": "q", "instruction_og": ins, "instruction_changed": ins, "edit_regions": []}
    d = doc("x/2", [{"id": "a", "quote": "Reports", "role": "MUST"}])
    _, errs, _ = compile_annotation(d, p)
    assert any("occurs 2 times" in e for e in errs)
    d["atoms"][0]["nth"] = 2
    need, errs, _ = compile_annotation(d, p)
    assert errs == [] and need.must[0].start_char == ins.index("Reports on")
    d["atoms"][0]["nth"] = 3
    assert any("out of range" in e for e in compile_annotation(d, p)[1])
    d2 = doc("x/2", [{"id": "a", "quote": "Reports", "role": "MUST"}, {"id": "b", "quote": "Reports", "role": "MUST", "nth": 1}])
    assert any("occurs 2 times" in e for e in compile_annotation(d2, p)[1])


def test_must_atom_cannot_be_used_by_two_relations():
    ins = "A holds. B holds. C holds."
    p = {"pair_id": "x/3", "query": "q", "instruction_og": ins, "instruction_changed": ins, "edit_regions": []}
    d = doc("x/3", [{"id": "a", "quote": "A holds", "role": "MUST"}, {"id": "b", "quote": "B holds", "role": "MUST"}, {"id": "c", "quote": "C holds", "role": "MUST"}],
            [{"type": "OR", "role": "MUST", "members": ["a", "b"]}, {"type": "OR", "role": "MUST", "members": ["a", "c"]}])
    assert any("used by 2 relations" in e for e in compile_annotation(d, p)[1])


def test_edit_regions_and_kind():
    assert edit_kind("A b c.", "A b c. New sentence here.") == "append"
    og, ch = "A b c d", "A b X d"
    assert edit_kind(og, ch) == "in_place"
    assert [ch[s:e] for s, e in edit_regions(og, ch)] == ["X"]
    og2, ch2 = "One two.", "One two. Three four five."
    assert [ch2[s:e] for s, e in edit_regions(og2, ch2)] == ["Three four five."]
    assert edit_regions("same text", "same text") == []
    assert normalize_ws("  a \n b\t c ") == "a b c"


def test_agreement_metrics():
    n1 = compile_annotation(YAML_001, pair("syn-001"))[0]
    n2 = compile_annotation(YAML_002, pair("syn-002"))[0]
    same = compare({"p1": n1, "p2": n2}, {"p1": n1, "p2": n2})
    assert same["span_match_iou_ge_0.5"]["f1"] == 1.0 and same["role_agreement_on_matched_spans"] == 1.0
    # annotator B drops the OnlyIf relation's atoms and flips one role
    d = json.loads(json.dumps(YAML_001))
    d["atoms"][1]["role"] = "MUST"            # dev: MUST_NOT -> MUST
    d["atoms"] = d["atoms"][:2]
    d["rules"] = []
    n1b = compile_annotation(d, pair("syn-001"))[0]
    diff = compare({"p1": n1}, {"p1": n1b})
    assert diff["span_match_iou_ge_0.5"]["tp"] == 2 and diff["span_match_iou_ge_0.5"]["fp_a_only"] == 2
    assert diff["role_agreement_on_matched_spans"] == 0.5
    assert diff["relation_presence"]["percent_agreement"] < 1.0
    assert iou((0, 10), (5, 15)) == pytest.approx(5 / 15) and iou((0, 5), (5, 9)) == 0.0
    assert cohen_kappa([1, 1, 1], [1, 1, 1]) is None                      # degenerate: no variation
    assert cohen_kappa([1, 0, 1, 0], [1, 0, 1, 0]) == 1.0 and cohen_kappa([], []) is None


def test_pilot_kit_end_to_end(tmp_path):
    raw = tmp_path / "raw" / "eval_mteb1.7.27"
    for t, n in (("robust04", 6), ("core17", 3), ("news21", 3)):
        (raw / t).mkdir(parents=True)
        rows = []
        for i in range(n):
            og = f"Relevant documents discuss topic {i}.  Reviews are not relevant."
            ch = og + " Editorials are not relevant." if i % 2 else og.replace("Reviews", "Reviews and blogs")
            rows.append({"_id": f"{t}{i}", "text": f"query {i}", "instruction_og": og, "instruction_changed": ch})
        (raw / t / "queries.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    out = tmp_path / "kit"
    def kit_cmd(dest, annotators):
        return [sys.executable, str(REPO / "scripts" / "make_pilot_kit.py"), "--raw", str(tmp_path / "raw"), "--out", str(dest),
                "--n", "6", "--seed", "3", "--annotators", *annotators]
    subprocess.run(kit_cmd(out, ["A1", "A2"]), check=True, capture_output=True)
    pairs = [json.loads(l) for l in (out / "pairs.jsonl").read_text().splitlines()]
    samp = json.loads((out / "sampling.json").read_text())
    assert len(pairs) == 6 and samp["allocation"] == {"robust04": 3, "core17": 2, "news21": 1}
    assert {p["edit_kind"] for p in pairs} == {"append", "in_place"} and all(p["edit_regions"] for p in pairs)
    docs = list(yaml.safe_load_all((out / "A1.yaml").read_text()))
    assert [d["pair_id"] for d in docs if d] == [p["pair_id"] for p in pairs] and all(d["status"] == "todo" for d in docs if d)
    assert (out / "A2.yaml").exists()
    first = (out / "A1.yaml").read_text()
    out2 = tmp_path / "kit2"
    subprocess.run(kit_cmd(out2, ["A1"]), check=True, capture_output=True)
    assert (out2 / "A1.yaml").read_text() == first                      # deterministic
    # fill one pair and run the validator CLI
    p0 = pairs[0]
    text = first.replace("status: todo", "status: final", 1).replace("atoms: []", f"atoms:\n  - {{id: a1, quote: \"Reviews\", role: MUST_NOT}}", 1)
    (tmp_path / "filled.yaml").write_text(text)
    res = subprocess.run([sys.executable, str(REPO / "scripts" / "validate_annotations.py"), "--pairs", str(out / "pairs.jsonl"),
                          "--file", str(tmp_path / "filled.yaml"), "--out", str(tmp_path / "c.jsonl")], capture_output=True, text=True)
    assert f"OK {p0['pair_id']}" in res.stdout and "todo" in res.stdout and res.returncode == 0
    assert json.loads((tmp_path / "c.jsonl").read_text().splitlines()[0])["pair_id"] == p0["pair_id"]
