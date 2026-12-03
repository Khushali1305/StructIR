"""Typed relevance-rule AST with Kleene three-valued logic (README §5.3).

Truth values describe the *proposition about a document* ("this document is policy-focused").
`UNKNOWN` means the evidence is insufficient; it is never silently converted to FALSE
(absence of mention is not violation; README §5.3, §6.2).

Operator semantics (design choices, documented so tests can pin them):
  NOT(a)              Kleene negation
  AND / OR            Kleene conjunction / disjunction (empty AND = TRUE, empty OR = FALSE)
  IMPLIES(a, c)       material implication  NOT(a) OR c   (antecedent FALSE => vacuously TRUE)
  ONLY_IF(s, r)       "s only if r"  ==  s => r.  NEVER r => s.  (kept as its own node to preserve surface form)
  EXCEPTION(rule, e)  "rule, unless e"  ==  rule OR e   (when the exception holds, the rule is not enforced)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Iterator, Mapping, Union


class Tri(str, Enum):
    TRUE = "true"
    FALSE = "false"
    UNKNOWN = "unknown"


def t_not(a: Tri) -> Tri:
    if a is Tri.TRUE:
        return Tri.FALSE
    if a is Tri.FALSE:
        return Tri.TRUE
    return Tri.UNKNOWN


def t_and(values) -> Tri:
    vals = list(values)
    if any(v is Tri.FALSE for v in vals):
        return Tri.FALSE
    if any(v is Tri.UNKNOWN for v in vals):
        return Tri.UNKNOWN
    return Tri.TRUE


def t_or(values) -> Tri:
    vals = list(values)
    if any(v is Tri.TRUE for v in vals):
        return Tri.TRUE
    if any(v is Tri.UNKNOWN for v in vals):
        return Tri.UNKNOWN
    return Tri.FALSE


@dataclass(frozen=True)
class Atom:
    id: str
    text: str                         # proposition about a document
    start_char: int | None = None     # span in the source instruction (provenance)
    end_char: int | None = None
    evidence_quote: str | None = None  # exact instruction substring [start_char:end_char]


@dataclass(frozen=True)
class Not:
    child: "Rule"


@dataclass(frozen=True)
class And:
    children: tuple["Rule", ...]


@dataclass(frozen=True)
class Or:
    children: tuple["Rule", ...]


@dataclass(frozen=True)
class Implies:
    antecedent: "Rule"
    consequent: "Rule"


@dataclass(frozen=True)
class OnlyIf:
    subject: "Rule"        # A in "A only if B"
    requirement: "Rule"    # B


@dataclass(frozen=True)
class Exception_:
    rule: "Rule"           # rule that normally applies
    exception: "Rule"      # condition under which it does not


Rule = Union[Atom, Not, And, Or, Implies, OnlyIf, Exception_]

Assignment = Mapping[str, Tri]


def evaluate(rule: Rule, assignment: Assignment) -> Tri:
    """Evaluate a rule under atom truth values. Atoms missing from `assignment` are UNKNOWN."""
    if isinstance(rule, Atom):
        return assignment.get(rule.id, Tri.UNKNOWN)
    if isinstance(rule, Not):
        return t_not(evaluate(rule.child, assignment))
    if isinstance(rule, And):
        return t_and(evaluate(c, assignment) for c in rule.children)
    if isinstance(rule, Or):
        return t_or(evaluate(c, assignment) for c in rule.children)
    if isinstance(rule, Implies):
        return t_or([t_not(evaluate(rule.antecedent, assignment)), evaluate(rule.consequent, assignment)])
    if isinstance(rule, OnlyIf):
        return t_or([t_not(evaluate(rule.subject, assignment)), evaluate(rule.requirement, assignment)])
    if isinstance(rule, Exception_):
        return t_or([evaluate(rule.rule, assignment), evaluate(rule.exception, assignment)])
    raise TypeError(f"unknown rule node: {type(rule)!r}")


def applicability(rule: Rule, assignment: Assignment) -> Tri:
    """Is a conditional rule *applicable* (antecedent holds)? FALSE => vacuous, not a violation.

    Only defined for Implies/OnlyIf/Exception_. For Exception_ the rule is applicable when the
    exception does NOT hold. Other nodes are always applicable (TRUE).
    """
    if isinstance(rule, Implies):
        return evaluate(rule.antecedent, assignment)
    if isinstance(rule, OnlyIf):
        return evaluate(rule.subject, assignment)
    if isinstance(rule, Exception_):
        return t_not(evaluate(rule.exception, assignment))
    return Tri.TRUE


def atoms(rule: Rule) -> Iterator[Atom]:
    if isinstance(rule, Atom):
        yield rule
    elif isinstance(rule, Not):
        yield from atoms(rule.child)
    elif isinstance(rule, (And, Or)):
        for c in rule.children:
            yield from atoms(c)
    elif isinstance(rule, Implies):
        yield from atoms(rule.antecedent)
        yield from atoms(rule.consequent)
    elif isinstance(rule, OnlyIf):
        yield from atoms(rule.subject)
        yield from atoms(rule.requirement)
    elif isinstance(rule, Exception_):
        yield from atoms(rule.rule)
        yield from atoms(rule.exception)
    else:
        raise TypeError(f"unknown rule node: {type(rule)!r}")


def depth(rule: Rule) -> int:
    """Nesting depth of the rule tree (atom = 1). Used by the complexity taxonomy (README §8.3)."""
    if isinstance(rule, Atom):
        return 1
    if isinstance(rule, Not):
        return 1 + depth(rule.child)
    if isinstance(rule, (And, Or)):
        return 1 + max((depth(c) for c in rule.children), default=0)
    if isinstance(rule, Implies):
        return 1 + max(depth(rule.antecedent), depth(rule.consequent))
    if isinstance(rule, OnlyIf):
        return 1 + max(depth(rule.subject), depth(rule.requirement))
    if isinstance(rule, Exception_):
        return 1 + max(depth(rule.rule), depth(rule.exception))
    raise TypeError(f"unknown rule node: {type(rule)!r}")


# ---- (de)serialisation -------------------------------------------------------------------

def to_dict(rule: Rule) -> dict:
    if isinstance(rule, Atom):
        d = {"op": "ATOM", "id": rule.id, "text": rule.text}
        if rule.start_char is not None:
            d.update(start_char=rule.start_char, end_char=rule.end_char, evidence_quote=rule.evidence_quote)
        return d
    if isinstance(rule, Not):
        return {"op": "NOT", "child": to_dict(rule.child)}
    if isinstance(rule, And):
        return {"op": "AND", "children": [to_dict(c) for c in rule.children]}
    if isinstance(rule, Or):
        return {"op": "OR", "children": [to_dict(c) for c in rule.children]}
    if isinstance(rule, Implies):
        return {"op": "IMPLIES", "antecedent": to_dict(rule.antecedent), "consequent": to_dict(rule.consequent)}
    if isinstance(rule, OnlyIf):
        return {"op": "ONLY_IF", "subject": to_dict(rule.subject), "requirement": to_dict(rule.requirement)}
    if isinstance(rule, Exception_):
        return {"op": "EXCEPTION", "rule": to_dict(rule.rule), "exception": to_dict(rule.exception)}
    raise TypeError(f"unknown rule node: {type(rule)!r}")


def from_dict(d: dict) -> Rule:
    op = d["op"]
    if op == "ATOM":
        return Atom(d["id"], d["text"], d.get("start_char"), d.get("end_char"), d.get("evidence_quote"))
    if op == "NOT":
        return Not(from_dict(d["child"]))
    if op == "AND":
        return And(tuple(from_dict(c) for c in d["children"]))
    if op == "OR":
        return Or(tuple(from_dict(c) for c in d["children"]))
    if op == "IMPLIES":
        return Implies(from_dict(d["antecedent"]), from_dict(d["consequent"]))
    if op == "ONLY_IF":
        return OnlyIf(from_dict(d["subject"]), from_dict(d["requirement"]))
    if op == "EXCEPTION":
        return Exception_(from_dict(d["rule"]), from_dict(d["exception"]))
    raise ValueError(f"unknown op {op!r}")
