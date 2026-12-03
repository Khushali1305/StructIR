"""Structural validation for annotations/parser outputs (README §7.4): unique IDs, valid spans."""
from __future__ import annotations

from . import ast as A
from .need import ANNOTATION_STATUSES, InformationNeed


class SchemaError(ValueError):
    pass


def validate_need(need: InformationNeed, instruction_text: str | None = None) -> None:
    """Raise SchemaError on: duplicate atom ids with different text, bad status, bad spans."""
    if need.annotation_status not in ANNOTATION_STATUSES:
        raise SchemaError(f"unknown annotation_status {need.annotation_status!r}")

    by_id: dict[str, A.Atom] = {}
    for _, rule in need.all_rules():
        for a in A.atoms(rule):
            prev = by_id.get(a.id)
            if prev is not None and prev.text != a.text:
                raise SchemaError(f"atom id {a.id!r} reused for different propositions")
            by_id[a.id] = a

    if instruction_text is not None:
        for a in by_id.values():
            if a.start_char is None and a.end_char is None and a.evidence_quote is None:
                continue
            if None in (a.start_char, a.end_char, a.evidence_quote):
                raise SchemaError(f"atom {a.id!r}: partial span provenance")
            if not (0 <= a.start_char <= a.end_char <= len(instruction_text)):
                raise SchemaError(f"atom {a.id!r}: span out of range")
            if instruction_text[a.start_char:a.end_char] != a.evidence_quote:
                raise SchemaError(f"atom {a.id!r}: span does not reconstruct evidence_quote")


def validate_assignment(need: InformationNeed, assignment) -> None:
    """Assignments may only reference atoms that exist in the need (guards silent typos)."""
    known = {a.id for a in need.atoms()}
    extra = set(assignment) - known
    if extra:
        raise SchemaError(f"assignment references unknown atom ids: {sorted(extra)}")
