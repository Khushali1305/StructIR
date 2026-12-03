import pytest

from structir.datasets import synthetic as syn
from structir.parsing.rule_based import parse_rule_based
from structir.reranking.transparent import component_scores
from structir.schemas import ast as A
from structir.schemas.ast import Atom, Tri
from structir.schemas.need import InformationNeed
from structir.schemas.validation import SchemaError, validate_assignment, validate_need

T, F, U = Tri.TRUE, Tri.FALSE, Tri.UNKNOWN
a, b = Atom("a", "A"), Atom("b", "B")


def test_only_if_direction():
    r = A.OnlyIf(a, b)                       # "A only if B"  ==  A => B
    assert A.evaluate(r, {"a": T, "b": F}) is F
    assert A.evaluate(r, {"a": F, "b": T}) is T      # NOT forced by B
    assert A.evaluate(r, {"a": T, "b": T}) is T
    reversed_rule = A.Implies(b, a)           # B => A is a DIFFERENT rule
    assert A.evaluate(reversed_rule, {"a": F, "b": T}) is F
    assert A.evaluate(r, {"a": F, "b": T}) != A.evaluate(reversed_rule, {"a": F, "b": T})


def test_or_is_not_and():
    need_or = InformationNeed("t", must=(A.Or((a, b)),))
    need_and = InformationNeed("t", must=(A.And((a, b)),))
    assign = {"a": T, "b": F}
    assert need_or.overall(assign) is T
    assert need_and.overall(assign) is F
    assert A.evaluate(A.Or((a, b)), {"a": F, "b": F}) is F


def test_negated_term_mention():
    """A doc that *mentions* the excluded phrase is not a violation; a keyword filter would wrongly flag it."""
    need = syn.gold_need("syn-001", "og")
    doc_id = "s1-d7"
    text = syn.CORPUS[doc_id].lower()
    naive_violation = "exclusively developed countries" in text
    assert naive_violation is True
    vals = need.evaluate(syn.EVIDENCE[doc_id])
    assert vals["must_not"] == [T]           # structured/semantic view: exclusion NOT triggered
    # (this tests the logic layer given hand labels; it does not test any NLI model)


def test_unknown_is_not_violation():
    need = syn.gold_need("syn-001", "og")
    assignment = syn.EVIDENCE["s1-d8"]       # a_emp is UNKNOWN
    assert need.evaluate(assignment)["must"] == [U]
    assert A.evaluate(a, {}) is U            # missing atom => UNKNOWN, never FALSE
    assert need.role_value("must_not", a, {}) is U
    assert component_scores(need, assignment)["must"] == 0.0          # neutral by default
    assert component_scores(need, syn.EVIDENCE["s1-d6"])["must"] == -1.0  # a real violation differs


def test_exception_scope():
    rev, new = Atom("r", "review"), Atom("n", "new data")
    r = A.Exception_(A.Not(rev), new)        # "exclude reviews unless they report new data"
    assert A.evaluate(r, {"r": T, "n": F}) is F
    assert A.evaluate(r, {"r": T, "n": T}) is T      # exception honoured
    assert A.evaluate(r, {"r": F, "n": F}) is T
    assert A.evaluate(r, {"r": T, "n": U}) is U


def test_conditional_non_applicable():
    need = syn.gold_need("syn-001", "changed")
    rule = need.conditional[0]
    nonapp = syn.EVIDENCE["s1-d1"]           # not policy-focused => antecedent false
    assert A.applicability(rule, nonapp) is F
    assert A.evaluate(rule, nonapp) is T     # vacuously satisfied...
    assert component_scores(need, nonapp)["conditional"] == 0.0   # ...but neither rewarded nor penalised
    assert component_scores(need, syn.EVIDENCE["s1-d4"])["conditional"] == -1.0   # applicable + violated
    assert component_scores(need, syn.EVIDENCE["s1-d3"])["conditional"] == 1.0


def test_ast_roundtrip_and_references():
    rule = A.Exception_(A.Not(a), A.And((a, A.Or((b, A.Not(b))))))
    assert A.from_dict(A.to_dict(rule)) == rule
    bad = InformationNeed("t", must=(Atom("x", "one"),), must_not=(Atom("x", "different"),))
    with pytest.raises(SchemaError):
        validate_need(bad)
    with pytest.raises(SchemaError):
        validate_assignment(syn.gold_need("syn-001", "og"), {"nonexistent": T})
    assert A.depth(rule) == 5


def test_parser_offsets():
    for pid in ("syn-001", "syn-002"):
        for v in ("og", "changed"):
            ins = syn.INSTR[(pid, v)]
            validate_need(syn.gold_need(pid, v), ins)
            validate_need(parse_rule_based(ins, syn.QUERIES[pid]), ins)
    bad_atom = Atom("z", "t", 0, 5, "WRONG")
    with pytest.raises(SchemaError):
        validate_need(InformationNeed("t", must=(bad_atom,)), "hello world")
    with pytest.raises(SchemaError):
        validate_need(InformationNeed("t", must=(Atom("z", "t", 0, 999, "x"),)), "hello world")


def _sig(rule):
    """Structure signature: operators + instruction quotes at the leaves (atom ids/texts ignored)."""
    if isinstance(rule, Atom):
        return ("ATOM", rule.evidence_quote)
    if isinstance(rule, A.Not):
        return ("NOT", _sig(rule.child))
    if isinstance(rule, (A.And, A.Or)):
        return (type(rule).__name__.upper(), tuple(_sig(c) for c in rule.children))
    if isinstance(rule, A.Implies):
        return ("IMPLIES", _sig(rule.antecedent), _sig(rule.consequent))
    if isinstance(rule, A.OnlyIf):
        return ("ONLY_IF", _sig(rule.subject), _sig(rule.requirement))
    return ("EXCEPTION", _sig(rule.rule), _sig(rule.exception))


def _need_sig(n):
    return (tuple(map(_sig, n.must)), tuple(map(_sig, n.must_not)), tuple(map(_sig, n.conditional)))


def test_p0_matches_gold_structure_on_synthetic_instructions():
    for pid in ("syn-001", "syn-002"):
        for v in ("og", "changed"):
            p0 = parse_rule_based(syn.INSTR[(pid, v)], syn.QUERIES[pid])
            assert _need_sig(p0) == _need_sig(syn.gold_need(pid, v)), (pid, v)
            assert p0.annotation_status == "machine_proposed"


def test_p0_does_not_invent_constraints():
    n = parse_rule_based("Please be thorough. Prefer recent studies.", "x")
    assert not n.must and not n.must_not and not n.conditional and not n.prefer
    assert len(n.ambiguities) == 2
