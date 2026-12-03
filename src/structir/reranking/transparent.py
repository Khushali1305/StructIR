"""Transparent weighted scorer (README §6.3). The weights are PLACEHOLDERS for plumbing tests; they are
not tuned and must be tuned on development data only before any real experiment.

score = alpha*topical + beta*must + gamma*must_not + delta*conditional
  topical     BM25(topic) divided by the max over the pool (0 if the max is 0)
  components  mean over items in the role, each item +1 satisfied / -1 violated / `unknown_value` unknown
              (README's  -gamma*violation  is an affine reparametrisation of satisfaction for known values)
  conditional a rule whose antecedent does not apply (applicability FALSE) contributes 0, not +1 and not -1
              (README §6.3: absence of the antecedent must not penalise -- or reward -- the consequent)
`unknown_value` defaults to 0 (neutral). That is a documented default, not a dev-tuned choice.
"""
from __future__ import annotations

from dataclasses import dataclass

from structir.schemas import ast as A
from structir.schemas.ast import Assignment, Tri
from structir.schemas.need import InformationNeed

ROLE_SETS = {
    "topic": frozenset(),
    "topic+must": frozenset({"must"}),
    "topic+must_not": frozenset({"must_not"}),
    "topic+must+must_not": frozenset({"must", "must_not"}),
    "full": frozenset({"must", "must_not", "conditional"}),
}


@dataclass(frozen=True)
class Weights:
    alpha: float = 1.0
    beta: float = 1.0
    gamma: float = 1.0
    delta: float = 1.0


def _val(v: Tri, unknown_value: float) -> float:
    return 1.0 if v is Tri.TRUE else (-1.0 if v is Tri.FALSE else unknown_value)


def component_scores(need: InformationNeed, assignment: Assignment, unknown_value: float = 0.0) -> dict[str, float]:
    comps: dict[str, list[float]] = {"must": [], "must_not": [], "conditional": []}
    for role, rule in need.all_rules():
        v = need.role_value(role, rule, assignment)
        if role == "conditional":
            app = A.applicability(rule, assignment)
            if app is Tri.FALSE:
                comps[role].append(0.0)          # vacuous: not applicable
                continue
            if app is Tri.UNKNOWN and v is Tri.UNKNOWN:
                comps[role].append(unknown_value)
                continue
        comps[role].append(_val(v, unknown_value))
    return {r: (sum(x) / len(x) if x else 0.0) for r, x in comps.items()}


def score_pool(topical: dict[str, float], need: InformationNeed, evidence: dict[str, Assignment],
               roles: frozenset[str], weights: Weights = Weights(), unknown_value: float = 0.0) -> dict[str, float]:
    mx = max(topical.values()) if topical else 0.0
    out: dict[str, float] = {}
    for d, t in topical.items():
        top = t / mx if mx > 0 else 0.0
        c = component_scores(need, evidence.get(d, {}), unknown_value)
        s = weights.alpha * top
        if "must" in roles:
            s += weights.beta * c["must"]
        if "must_not" in roles:
            s += weights.gamma * c["must_not"]
        if "conditional" in roles:
            s += weights.delta * c["conditional"]
        out[d] = s
    return out
