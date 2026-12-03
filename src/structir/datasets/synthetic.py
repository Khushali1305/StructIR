"""SYNTHETIC smoke collection. NOT FollowIR data, NOT a benchmark, NOT human-annotated.

Everything here (instructions, documents, qrels, evidence labels, gold structures) was hand-written by
the implementer (Claude) for plumbing tests. Its qrels are internally consistent with the gold structure
(checked in tests) -- which also means any method using the gold structure will look good here by
construction. It proves nothing about retrieval quality.

Design mirrors FollowIR's edit protocol: the edited instruction only ADDS constraints, so some
originally-relevant docs become non-relevant (the "changed docs"); nothing becomes newly relevant.
"""
from __future__ import annotations

from structir.datasets.pairs import PairedDataset, PairedTopic
from structir.schemas import ast as A
from structir.schemas.ast import Tri
from structir.schemas.need import InformationNeed

T, F, U = Tri.TRUE, Tri.FALSE, Tri.UNKNOWN
SYNTHETIC_LABEL = "SYNTHETIC_SMOKE_DATA_NOT_FOLLOWIR"

CORPUS = {
    # ---- syn-001: renewable energy adoption ----
    "s1-d1": "Household survey of solar mini-grid adoption in rural Kenya reports observed adoption rates and renewable energy uptake by income group.",
    "s1-d2": "Empirical study of wind and solar adoption in Germany and Denmark, covering only developed countries, with measured renewable energy installation data.",
    "s1-d3": "Analysis of renewable energy subsidies in India with measured effects of the subsidy on solar adoption across districts.",
    "s1-d4": "Bangladesh national energy policy white paper with a descriptive census of installed solar home systems; it does not analyse what the policy changed.",
    "s1-d5": "Ethiopia renewable energy policy report containing adoption statistics for off-grid solar; the policy's causal effect on adoption is not assessed.",
    "s1-d6": "Simulation model of solar adoption in Vietnam under hypothetical tariffs; no observed data are used.",
    "s1-d7": "Field study of biogas adoption in Nepal. A limitation is that earlier work covered exclusively developed countries, which this study does not.",
    "s1-d8": "Short abstract on rooftop solar adoption in Pakistan; full text is not available.",
    # ---- syn-002: urban air quality ----
    "s2-e1": "Roadside PM2.5 sensor network in Delhi reporting measured pollutant concentrations over twelve months.",
    "s2-e2": "Literature review of urban NO2 studies summarising prior findings; no new measurements are reported.",
    "s2-e3": "Review of urban ozone monitoring that also reports new measured concentrations from a three-city campaign.",
    "s2-e4": "Indoor classroom monitoring of CO2 and particulates in an urban school, with measured concentrations, conducted only indoors.",
    "s2-e5": "Dispersion model estimates of urban air pollution; concentrations are modelled, not measured.",
    "s2-e6": "Essay on clean air zone policy for urban centres; no measurements.",
    "s2-e7": "Abstract of a monitoring campaign in Lagos; methods and setting are not provided.",
    "s2-e8": "Measured particulate concentrations in an urban open-plan office, a study conducted only indoors.",
}

# Atom truth per document (hand-labelled). Missing atom => UNKNOWN.
EVIDENCE = {
    "s1-d1": {"a_emp": T, "a_devonly": F, "a_policy": F, "a_effects": F},
    "s1-d2": {"a_emp": T, "a_devonly": T, "a_policy": F, "a_effects": F},
    "s1-d3": {"a_emp": T, "a_devonly": F, "a_policy": T, "a_effects": T},
    "s1-d4": {"a_emp": T, "a_devonly": F, "a_policy": T, "a_effects": F},
    "s1-d5": {"a_emp": T, "a_devonly": F, "a_policy": T, "a_effects": F},
    "s1-d6": {"a_emp": F, "a_devonly": F, "a_policy": F, "a_effects": F},
    "s1-d7": {"a_emp": T, "a_devonly": F, "a_policy": F, "a_effects": F},   # mentions the excluded phrase; NOT a violation
    "s1-d8": {"a_emp": U, "a_devonly": F, "a_policy": F, "a_effects": F},
    "s2-e1": {"p_meas": T, "p_review": F, "p_newdata": T, "p_indoor": F},
    "s2-e2": {"p_meas": T, "p_review": T, "p_newdata": F, "p_indoor": F},
    "s2-e3": {"p_meas": T, "p_review": T, "p_newdata": T, "p_indoor": F},
    "s2-e4": {"p_meas": T, "p_review": F, "p_newdata": T, "p_indoor": T},
    "s2-e5": {"p_meas": F, "p_review": F, "p_newdata": F, "p_indoor": F},
    "s2-e6": {"p_meas": F, "p_review": F, "p_newdata": F, "p_indoor": F},
    "s2-e7": {"p_meas": U, "p_review": F, "p_newdata": U, "p_indoor": U},
    "s2-e8": {"p_meas": T, "p_review": F, "p_newdata": T, "p_indoor": T},
}

QUERIES = {"syn-001": "renewable energy adoption in developing countries", "syn-002": "urban air quality monitoring"}

INSTR = {
    ("syn-001", "og"): "Relevant documents report empirical evidence on renewable energy adoption. Documents concerning exclusively developed countries are not relevant.",
    ("syn-001", "changed"): "Relevant documents report empirical evidence on renewable energy adoption. Documents concerning exclusively developed countries are not relevant. Policy-focused documents are relevant only if they report measured effects on adoption.",
    ("syn-002", "og"): "Relevant documents report measured pollutant concentrations. Literature reviews are not relevant unless they also report new measurements.",
    ("syn-002", "changed"): "Relevant documents report measured pollutant concentrations. Literature reviews are not relevant unless they also report new measurements. Studies conducted only indoors are not relevant.",
}

# qrels are AUTHORED by hand (by the implementer), binary. Docs with UNKNOWN evidence are marked relevant
# (as if judged on full text) in both variants.
QRELS_OG = {
    "syn-001": {"s1-d1": 1, "s1-d2": 0, "s1-d3": 1, "s1-d4": 1, "s1-d5": 1, "s1-d6": 0, "s1-d7": 1, "s1-d8": 1},
    "syn-002": {"s2-e1": 1, "s2-e2": 0, "s2-e3": 1, "s2-e4": 1, "s2-e5": 0, "s2-e6": 0, "s2-e7": 1, "s2-e8": 1},
}
QRELS_CHANGED = {
    "syn-001": {**QRELS_OG["syn-001"], "s1-d4": 0, "s1-d5": 0},
    "syn-002": {**QRELS_OG["syn-002"], "s2-e4": 0, "s2-e8": 0},
}


def _atom(aid: str, text: str, instruction: str, quote: str) -> A.Atom:
    start = instruction.find(quote)
    assert start >= 0, (aid, quote)
    return A.Atom(aid, text, start, start + len(quote), quote)


def gold_need(pair_id: str, variant: str) -> InformationNeed:
    """P3 oracle structure (diagnostic upper bound only; README §5.4). Quotes are exact instruction spans."""
    ins = INSTR[(pair_id, variant)]
    src = {"dataset": SYNTHETIC_LABEL, "pair_id": pair_id, "variant": variant}
    if pair_id == "syn-001":
        emp = _atom("a_emp", "document reports empirical evidence on renewable energy adoption", ins,
                    "report empirical evidence on renewable energy adoption")
        dev = _atom("a_devonly", "document concerns exclusively developed countries", ins,
                    "Documents concerning exclusively developed countries")
        cond: tuple = ()
        if variant == "changed":
            pol = _atom("a_policy", "document is policy-focused", ins, "Policy-focused documents")
            eff = _atom("a_effects", "document reports measured effects on adoption", ins,
                        "report measured effects on adoption")
            cond = (A.OnlyIf(pol, eff),)
        return InformationNeed(topic=QUERIES[pair_id], must=(emp,), must_not=(dev,), conditional=cond,
                               source=src, annotation_status="synthetic_gold")
    meas = _atom("p_meas", "document reports measured pollutant concentrations", ins,
                 "report measured pollutant concentrations")
    rev = _atom("p_review", "document is a literature review", ins, "Literature reviews")
    new = _atom("p_newdata", "document reports new measurements", ins, "report new measurements")
    must_not: tuple = ()
    if variant == "changed":
        must_not = (_atom("p_indoor", "study was conducted only indoors", ins, "Studies conducted only indoors"),)
    return InformationNeed(topic=QUERIES[pair_id], must=(meas,), must_not=must_not,
                           conditional=(A.Exception_(A.Not(rev), new),), source=src,
                           annotation_status="synthetic_gold")


def build_dataset() -> PairedDataset:
    topics = []
    for pid in ("syn-001", "syn-002"):
        pool = tuple(sorted(QRELS_OG[pid]))
        topics.append(PairedTopic(pid, QUERIES[pid], INSTR[(pid, "og")], INSTR[(pid, "changed")],
                                  QRELS_OG[pid], QRELS_CHANGED[pid], pool))
    return PairedDataset("synthetic_smoke", CORPUS, tuple(topics),
                         {"label": SYNTHETIC_LABEL, "authored_by": "implementer (Claude), not human annotators"})
