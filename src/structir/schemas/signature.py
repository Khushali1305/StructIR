"""Structure signature: operators + instruction quotes at the leaves (atom ids/texts ignored). Used to compare structures."""
from __future__ import annotations

from . import ast as A
from .need import InformationNeed


def rule_signature(rule):
    if isinstance(rule, A.Atom):
        return ("ATOM", rule.evidence_quote)
    if isinstance(rule, A.Not):
        return ("NOT", rule_signature(rule.child))
    if isinstance(rule, (A.And, A.Or)):
        return (type(rule).__name__.upper(), tuple(rule_signature(c) for c in rule.children))
    if isinstance(rule, A.Implies):
        return ("IMPLIES", rule_signature(rule.antecedent), rule_signature(rule.consequent))
    if isinstance(rule, A.OnlyIf):
        return ("ONLY_IF", rule_signature(rule.subject), rule_signature(rule.requirement))
    return ("EXCEPTION", rule_signature(rule.rule), rule_signature(rule.exception))


def need_signature(n: InformationNeed):
    return (tuple(map(rule_signature, n.must)), tuple(map(rule_signature, n.must_not)), tuple(map(rule_signature, n.conditional)))
