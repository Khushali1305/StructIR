"""InformationNeed: the typed {TOPIC, MUST, MUST_NOT, CONDITIONAL} record (README §5.1, §5.2, §7.4).

Fields are optional/empty by design: do NOT force every instruction into four non-empty fields.

Role semantics
  must         each item is a proposition that should hold of a relevant document
  must_not     each item is an *exclusion condition* X; the document satisfies the rule iff NOT X
  conditional  each item is a full rule (Implies / OnlyIf / Exception_) evaluated as-is
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping

from . import ast as A
from .ast import Assignment, Rule, Tri

SCHEMA_VERSION = "0.1"
ANNOTATION_STATUSES = ("machine_proposed", "human_annotated", "adjudicated", "synthetic_gold")


@dataclass(frozen=True)
class InformationNeed:
    topic: str
    must: tuple[Rule, ...] = ()
    must_not: tuple[Rule, ...] = ()
    conditional: tuple[Rule, ...] = ()
    prefer: tuple[Rule, ...] = ()       # only if explicitly stated in the instruction; never invented
    context: tuple[str, ...] = ()
    ambiguities: tuple[str, ...] = ()
    source: Mapping[str, str] = field(default_factory=dict)
    annotation_status: str = "machine_proposed"
    schema_version: str = SCHEMA_VERSION

    def all_rules(self) -> list[tuple[str, Rule]]:
        out: list[tuple[str, Rule]] = []
        out += [("must", r) for r in self.must]
        out += [("must_not", r) for r in self.must_not]
        out += [("conditional", r) for r in self.conditional]
        return out

    def atoms(self) -> list[A.Atom]:
        seen: dict[str, A.Atom] = {}
        for _, r in self.all_rules():
            for a in A.atoms(r):
                seen.setdefault(a.id, a)
        return list(seen.values())

    def role_value(self, role: str, rule: Rule, assignment: Assignment) -> Tri:
        """Truth value of 'the document satisfies this rule' given the role semantics."""
        if role == "must":
            return A.evaluate(rule, assignment)
        if role == "must_not":
            return A.t_not(A.evaluate(rule, assignment))
        if role == "conditional":
            return A.evaluate(rule, assignment)
        raise ValueError(f"unknown role {role!r}")

    def evaluate(self, assignment: Assignment) -> dict[str, list[Tri]]:
        """Per-role lists of 'rule satisfied' truth values (TRUE=satisfied, FALSE=violated, UNKNOWN)."""
        out: dict[str, list[Tri]] = {"must": [], "must_not": [], "conditional": []}
        for role, rule in self.all_rules():
            out[role].append(self.role_value(role, rule, assignment))
        return out

    def overall(self, assignment: Assignment) -> Tri:
        vals = [v for vs in self.evaluate(assignment).values() for v in vs]
        return A.t_and(vals)


def need_to_dict(need: InformationNeed) -> dict:
    return {"schema_version": need.schema_version, "topic": need.topic,
            "must": [A.to_dict(r) for r in need.must], "must_not": [A.to_dict(r) for r in need.must_not],
            "conditional": [A.to_dict(r) for r in need.conditional], "prefer": [A.to_dict(r) for r in need.prefer],
            "context": list(need.context), "ambiguities": list(need.ambiguities),
            "source": dict(need.source), "annotation_status": need.annotation_status}


def need_from_dict(d: dict) -> InformationNeed:
    return InformationNeed(topic=d["topic"], must=tuple(A.from_dict(x) for x in d.get("must", [])),
                           must_not=tuple(A.from_dict(x) for x in d.get("must_not", [])),
                           conditional=tuple(A.from_dict(x) for x in d.get("conditional", [])),
                           prefer=tuple(A.from_dict(x) for x in d.get("prefer", [])), context=tuple(d.get("context", [])),
                           ambiguities=tuple(d.get("ambiguities", [])), source=dict(d.get("source", {})),
                           annotation_status=d.get("annotation_status", "machine_proposed"),
                           schema_version=d.get("schema_version", SCHEMA_VERSION))
