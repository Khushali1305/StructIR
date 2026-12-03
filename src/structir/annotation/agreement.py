"""Agreement between two sets of compiled annotations (README section 7/M3). Tiny samples: report counts next to every
statistic, and prefer percent agreement alongside kappa (kappa is unstable with few items and skewed prevalence)."""
from __future__ import annotations

from structir.schemas import ast as A
from structir.schemas.need import InformationNeed

RELS = ("OR", "AND", "ONLY_IF", "IMPLIES", "EXCEPTION")
ROLE_NAMES = ("MUST", "MUST_NOT", "CONDITION")


def atom_items(need: InformationNeed) -> list[dict]:
    out = []
    for role, rules in (("MUST", need.must), ("MUST_NOT", need.must_not), ("CONDITION", need.conditional)):
        for r in rules:
            for a in A.atoms(r):
                out.append({"span": (a.start_char, a.end_char), "role": role})
    return out


def rel_ops(need: InformationNeed) -> set[str]:
    found: set[str] = set()

    def walk(r):
        names = {A.Or: "OR", A.And: "AND", A.OnlyIf: "ONLY_IF", A.Implies: "IMPLIES", A.Exception_: "EXCEPTION"}
        if type(r) in names:
            found.add(names[type(r)])
        for child in ("child", "antecedent", "consequent", "subject", "requirement", "rule", "exception"):
            if hasattr(r, child):
                walk(getattr(r, child))
        for c in getattr(r, "children", ()):
            walk(c)

    for _, r in need.all_rules():
        walk(r)
    return found


def iou(a: tuple[int, int], b: tuple[int, int]) -> float:
    inter = max(0, min(a[1], b[1]) - max(a[0], b[0]))
    union = (a[1] - a[0]) + (b[1] - b[0]) - inter
    return inter / union if union else 0.0


def match_atoms(a_items: list[dict], b_items: list[dict], thr: float = 0.5) -> list[tuple[int, int]]:
    cands = sorted(((iou(x["span"], y["span"]), i, j) for i, x in enumerate(a_items) for j, y in enumerate(b_items)), reverse=True)
    used_a, used_b, pairs = set(), set(), []
    for s, i, j in cands:
        if s >= thr and i not in used_a and j not in used_b:
            used_a.add(i); used_b.add(j); pairs.append((i, j))
    return pairs


def cohen_kappa(x: list[int], y: list[int]) -> float | None:
    n = len(x)
    if n == 0:
        return None
    po = sum(a == b for a, b in zip(x, y)) / n
    p1x, p1y = sum(x) / n, sum(y) / n
    pe = p1x * p1y + (1 - p1x) * (1 - p1y)
    return None if pe == 1 else (po - pe) / (1 - pe)


def compare(needs_a: dict[str, InformationNeed], needs_b: dict[str, InformationNeed]) -> dict:
    ids = sorted(set(needs_a) & set(needs_b))
    tp = fp = fn = role_agree = 0
    role_a, role_b, rel_a, rel_b = [], [], [], []
    for pid in ids:
        ai, bi = atom_items(needs_a[pid]), atom_items(needs_b[pid])
        m = match_atoms(ai, bi)
        tp += len(m); fp += len(ai) - len(m); fn += len(bi) - len(m)
        role_agree += sum(ai[i]["role"] == bi[j]["role"] for i, j in m)
        ra = {x["role"] for x in ai}; rb = {x["role"] for x in bi}
        role_a += [int(r in ra) for r in ROLE_NAMES]; role_b += [int(r in rb) for r in ROLE_NAMES]
        oa, ob = rel_ops(needs_a[pid]), rel_ops(needs_b[pid])
        rel_a += [int(r in oa) for r in RELS]; rel_b += [int(r in ob) for r in RELS]
    prec = tp / (tp + fp) if tp + fp else None
    rec = tp / (tp + fn) if tp + fn else None
    f1 = 2 * prec * rec / (prec + rec) if prec and rec else (0.0 if prec is not None and rec is not None else None)
    pct = lambda x, y: (sum(a == b for a, b in zip(x, y)) / len(x)) if x else None  # noqa: E731
    return {"n_pairs": len(ids), "span_match_iou_ge_0.5": {"tp": tp, "fp_a_only": fp, "fn_b_only": fn, "precision": prec, "recall": rec, "f1": f1},
            "role_agreement_on_matched_spans": (role_agree / tp) if tp else None,
            "type_presence": {"items": len(role_a), "percent_agreement": pct(role_a, role_b), "kappa": cohen_kappa(role_a, role_b)},
            "relation_presence": {"items": len(rel_a), "percent_agreement": pct(rel_a, rel_b), "kappa": cohen_kappa(rel_a, rel_b)}}
