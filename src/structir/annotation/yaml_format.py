"""Human-friendly annotation format (YAML) -> InformationNeed, with strict validation (README section 7, M3).

Annotators copy VERBATIM quotes from the (whitespace-collapsed) CHANGED instruction; character offsets are computed
here, never typed by hand. Role semantics follow schemas/need.py:
  MUST       proposition that must hold of a relevant doc
  MUST_NOT   exclusion condition X (doc is excluded if X). "If the document discusses Z, ignore it" == MUST_NOT(Z)
  CONDITION  only used as a part of a relation (ONLY_IF / IMPLIES / EXCEPTION)
Relations:
  OR         {type, role: MUST, members: [...]}      at least ONE member must hold   ("relevant if it discusses X or Y")
  AND        {type, role: MUST_NOT, members: [...]}  excluded only if ALL members hold   ("not relevant if it is both X and Y")
             (OR+MUST_NOT and AND+MUST are rejected: they equal separate atoms, and allowing them only creates spurious disagreement)
  ONLY_IF    {subject, requirement}   "A is relevant only if B"            (A => B, never B => A)
  IMPLIES    {antecedent, consequent} "if A then B" where B is a property of a relevant doc
  EXCEPTION  {rule, exception}        rule = MUST_NOT atom; "not relevant unless E"
No PREFER role: preferences are only annotated if explicit, and are out of scope for v0.1.
"""
from __future__ import annotations

import re
from difflib import SequenceMatcher

from structir.schemas import ast as A
from structir.schemas.need import InformationNeed
from structir.schemas.validation import SchemaError, validate_need

ROLES = ("MUST", "MUST_NOT", "CONDITION")
REL_TYPES = ("OR", "AND", "ONLY_IF", "IMPLIES", "EXCEPTION")
STATUSES = ("todo", "draft", "final")


def normalize_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def edit_regions(og: str, ch: str) -> list[tuple[int, int]]:
    """Character spans of the CHANGED text that are inserted or rewritten relative to the original (word-level diff)."""
    og_t = [m.group() for m in re.finditer(r"\S+", og)]
    ch_m = list(re.finditer(r"\S+", ch))
    ops = SequenceMatcher(None, og_t, [m.group() for m in ch_m], autojunk=False).get_opcodes()
    regions: list[tuple[int, int]] = []
    for tag, _, _, j1, j2 in ops:
        if tag in ("replace", "insert") and j2 > j1:
            s, e = ch_m[j1].start(), ch_m[j2 - 1].end()
            if regions and s - regions[-1][1] <= 1:
                regions[-1] = (regions[-1][0], e)
            else:
                regions.append((s, e))
    return regions


def edit_kind(og: str, ch: str) -> str:
    return "append" if ch.startswith(og) else "in_place"


def _find_all(text: str, quote: str) -> list[int]:
    out, i = [], text.find(quote)
    while i != -1:
        out.append(i)
        i = text.find(quote, i + 1)
    return out


def compile_annotation(doc: dict, pair: dict) -> tuple[InformationNeed | None, list[str], dict]:
    """Returns (need or None, errors, extras). extras['atoms'] lists {id, role, start, end, in_edit}."""
    errs: list[str] = []
    ins = pair["instruction_changed"]
    regions = [tuple(r) for r in pair.get("edit_regions", [])]
    if doc.get("pair_id") != pair["pair_id"]:
        errs.append(f"pair_id mismatch: {doc.get('pair_id')!r} vs {pair['pair_id']!r}")
    if not doc.get("annotator_id"):
        errs.append("annotator_id missing")
    atoms_raw = doc.get("atoms") or []
    rules_raw = doc.get("rules") or []
    atoms: dict[str, A.Atom] = {}
    roles: dict[str, str] = {}
    extras_atoms = []
    for i, a in enumerate(atoms_raw):
        aid, quote, role = a.get("id"), a.get("quote"), a.get("role")
        where = f"atom #{i + 1} ({aid!r})"
        if not aid or not isinstance(aid, str):
            errs.append(f"{where}: missing id"); continue
        if aid in atoms:
            errs.append(f"{where}: duplicate id"); continue
        if role not in ROLES:
            errs.append(f"{where}: role must be one of {ROLES}, got {role!r}"); continue
        if not quote or not isinstance(quote, str):
            errs.append(f"{where}: quote missing"); continue
        hits = _find_all(ins, quote)
        if not hits:
            errs.append(f"{where}: quote not found verbatim in the changed instruction (case-sensitive; text is whitespace-collapsed): {quote!r}"); continue
        nth = a.get("nth")
        if len(hits) > 1 and nth is None:
            errs.append(f"{where}: quote occurs {len(hits)} times; add `nth: 1..{len(hits)}`"); continue
        k = (nth or 1) - 1
        if not (0 <= k < len(hits)):
            errs.append(f"{where}: nth={nth} out of range (1..{len(hits)})"); continue
        s = hits[k]; e = s + len(quote)
        atoms[aid] = A.Atom(aid, quote, s, e, quote)
        roles[aid] = role
        extras_atoms.append({"id": aid, "role": role, "start": s, "end": e,
                             "in_edit": any(s < r1 and r0 < e for r0, r1 in regions) if regions else None})
    consumed: dict[str, int] = {}

    def need_atom(rid, expect_roles, where):
        if rid not in atoms:
            errs.append(f"{where}: unknown atom id {rid!r}"); return None
        if roles[rid] not in expect_roles:
            errs.append(f"{where}: atom {rid!r} has role {roles[rid]}, expected one of {expect_roles}"); return None
        consumed[rid] = consumed.get(rid, 0) + 1
        return atoms[rid]

    must, must_not, cond = [], [], []
    for i, r in enumerate(rules_raw):
        t = r.get("type")
        where = f"rule #{i + 1} ({t})"
        if t not in REL_TYPES:
            errs.append(f"{where}: type must be one of {REL_TYPES}"); continue
        if t in ("OR", "AND"):
            role = r.get("role")
            members = r.get("members") or []
            if role not in ("MUST", "MUST_NOT") or len(members) < 2:
                errs.append(f"{where}: needs role MUST|MUST_NOT and >=2 members"); continue
            if (t, role) in (("OR", "MUST_NOT"), ("AND", "MUST")):
                same = "NOT(X or Y) = NOT X and NOT Y" if t == "OR" else "(X and Y) required = X required and Y required"
                errs.append(f"{where}: {t} with role {role} is logically identical to listing the atoms separately ({same}); "
                            f"list them as separate {role} atoms and drop this rule")
                continue
            ms = [need_atom(m, (role,), where) for m in members]
            if None in ms:
                continue
            node = (A.Or if t == "OR" else A.And)(tuple(ms))
            (must if role == "MUST" else must_not).append(node)
        elif t == "ONLY_IF":
            s, q = need_atom(r.get("subject"), ("CONDITION",), where), need_atom(r.get("requirement"), ("CONDITION",), where)
            if s and q:
                cond.append(A.OnlyIf(s, q))
        elif t == "IMPLIES":
            s, q = need_atom(r.get("antecedent"), ("CONDITION",), where), need_atom(r.get("consequent"), ("CONDITION",), where)
            if s and q:
                cond.append(A.Implies(s, q))
        else:  # EXCEPTION
            s, q = need_atom(r.get("rule"), ("MUST_NOT",), where), need_atom(r.get("exception"), ("CONDITION",), where)
            if s and q:
                cond.append(A.Exception_(A.Not(s), q))
    for aid, role in roles.items():
        n = consumed.get(aid, 0)
        if role in ("MUST", "MUST_NOT"):
            if n > 1:
                errs.append(f"atom {aid!r}: used by {n} relations (max 1 for {role})")
            elif n == 0:
                (must if role == "MUST" else must_not).append(atoms[aid])
        elif n == 0:
            errs.append(f"atom {aid!r}: role CONDITION but not used in any relation")
    if doc.get("status") == "final" and not atoms and not doc.get("ambiguities"):
        errs.append("status final but no atoms and no ambiguity noted")
    status = {"human": "human_annotated", "machine": "machine_proposed"}.get(doc.get("source", "human"), "human_annotated")
    if doc.get("adjudicated"):
        status = "adjudicated"
    need = InformationNeed(topic=pair.get("query", ""), must=tuple(must), must_not=tuple(must_not), conditional=tuple(cond),
                           ambiguities=tuple(doc.get("ambiguities") or ()),
                           source={"pair_id": pair["pair_id"], "annotator_id": str(doc.get("annotator_id")), "variant": "changed"},
                           annotation_status=status)
    if not errs:
        try:
            validate_need(need, ins)
        except SchemaError as e:
            errs.append(f"schema validation: {e}")
    return (need if not errs else None), errs, {"atoms": extras_atoms}
