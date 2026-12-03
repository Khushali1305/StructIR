"""P1: prompted parser (README section 5.4). Output is the SAME dict format as the human annotation YAML, compiled and validated by
`compile_annotation`, so a machine parse and a human annotation are directly comparable. Failures never crash a run: they return
`need=None` plus the reasons so the caller can fall back to the full-instruction baseline (README section 6.5).
Few-shot examples are SYNTHETIC (never taken from the 104 test pairs or the annotation pilot)."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from structir.annotation.yaml_format import compile_annotation
from structir.llm.batch import run_prompts
from structir.schemas.need import InformationNeed
from structir.utils.hashing import sha256_text

PROMPT_PATH = Path(__file__).resolve().parents[3] / "prompts" / "parser_v1.txt"

FEWSHOT = [
    {"query": "renewable energy adoption in developing countries",
     "instruction": "Relevant documents report empirical evidence on renewable energy adoption. Documents concerning exclusively developed countries are not relevant. Policy-focused documents are relevant only if they report measured effects on adoption.",
     "output": {"atoms": [
         {"id": "a1", "quote": "report empirical evidence on renewable energy adoption", "role": "MUST"},
         {"id": "a2", "quote": "Documents concerning exclusively developed countries", "role": "MUST_NOT"},
         {"id": "a3", "quote": "Policy-focused documents", "role": "CONDITION"},
         {"id": "a4", "quote": "report measured effects on adoption", "role": "CONDITION"}],
         "rules": [{"type": "ONLY_IF", "subject": "a3", "requirement": "a4"}], "ambiguities": []}},
    {"query": "urban air quality monitoring",
     "instruction": "Relevant documents report measured pollutant concentrations. Literature reviews are not relevant unless they also report new measurements. Studies conducted only indoors are not relevant.",
     "output": {"atoms": [
         {"id": "a1", "quote": "report measured pollutant concentrations", "role": "MUST"},
         {"id": "a2", "quote": "Literature reviews", "role": "MUST_NOT"},
         {"id": "a3", "quote": "report new measurements", "role": "CONDITION"},
         {"id": "a4", "quote": "Studies conducted only indoors", "role": "MUST_NOT"}],
         "rules": [{"type": "EXCEPTION", "rule": "a2", "exception": "a3"}], "ambiguities": []}},
    {"query": "adult education programs",
     "instruction": "Tell me about adult education. Relevant documents describe programs that teach cooking to adults or programs that teach nutrition to adults. If the document is about restaurant reviews, ignore it. Pieces that praise a chef but never mention a recipe are not relevant.",
     "output": {"atoms": [
         {"id": "a1", "quote": "programs that teach cooking to adults", "role": "MUST"},
         {"id": "a2", "quote": "programs that teach nutrition to adults", "role": "MUST"},
         {"id": "a3", "quote": "restaurant reviews", "role": "MUST_NOT"},
         {"id": "a4", "quote": "Pieces that praise a chef but never mention a recipe", "role": "MUST_NOT"}],
         "rules": [{"type": "OR", "role": "MUST", "members": ["a1", "a2"]}],
         "ambiguities": ["complex_condition: 'praise a chef but never mention a recipe' contains an internal negation"]}},
]


def _prompt_template() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def prompt_version() -> str:
    return "parser_v1:" + sha256_text(_prompt_template())[:8]


def render_examples() -> str:
    parts = []
    for i, ex in enumerate(FEWSHOT, 1):
        parts.append(f"EXAMPLE {i}\nQUERY: {ex['query']}\nINSTRUCTION: {ex['instruction']}\nJSON: {json.dumps(ex['output'], ensure_ascii=False)}")
    return "\n\n".join(parts)


def build_prompt(query: str, instruction: str, repair_errors: list[str] | None = None, previous: str | None = None) -> str:
    p = _prompt_template().replace("<<EXAMPLES>>", render_examples()).replace("<<QUERY>>", query).replace("<<INSTRUCTION>>", instruction)
    if repair_errors:
        p += (f"\n{previous}\n\nYour JSON above had these problems:\n" + "\n".join(f"- {e}" for e in repair_errors)
              + "\nOutput the corrected full JSON object only.\nJSON:")
    return p


def extract_json(text: str):
    m = re.search(r"\{.*\}", text, flags=re.S)
    if not m:
        return None
    try:
        obj = json.loads(m.group())
    except json.JSONDecodeError:
        return None
    return obj if isinstance(obj, dict) else None


@dataclass
class ParseResult:
    pair_id: str
    need: InformationNeed | None
    errors: list[str] = field(default_factory=list)
    repaired: bool = False
    raw: list[str] = field(default_factory=list)
    atoms: list[dict] = field(default_factory=list)


def parse_pair(client, cache, pair: dict, annotator_id: str | None = None, repair: bool = True) -> ParseResult:
    """pair: dict with pair_id, query, instruction_changed (and optional edit_regions)."""
    aid = annotator_id or f"P1/{client.name}"
    res = ParseResult(pair["pair_id"], None)
    prompt = build_prompt(pair["query"], pair["instruction_changed"])
    for attempt in range(2 if repair else 1):
        r = run_prompts(client, [prompt], cache, workers=1, max_tokens=1500, temperature=0.0)[0]
        if r.text is None:
            res.errors = [f"llm error: {r.error}"]
            return res
        res.raw.append(r.text)
        obj = extract_json(r.text)
        if obj is None:
            errs = ["output was not a JSON object"]
        else:
            doc = {"pair_id": pair["pair_id"], "annotator_id": aid, "status": "final", "source": "machine",
                   "atoms": obj.get("atoms") or [], "rules": obj.get("rules") or [], "ambiguities": obj.get("ambiguities") or []}
            if not doc["atoms"] and not doc["ambiguities"]:
                # The prompt allows "nothing qualifies -> empty lists"; the human-annotation rule would reject that as
                # an unfinished file. For a machine parse, record it explicitly instead of failing (bug fix 2026-12-02).
                doc["ambiguities"] = ["no_conditions: the parser found no relevance condition"]
            need, errs, extras = compile_annotation(doc, pair)
            if not errs:
                res.need, res.errors, res.repaired, res.atoms = need, [], attempt == 1, extras["atoms"]
                return res
        res.errors = errs
        prompt = build_prompt(pair["query"], pair["instruction_changed"], errs, r.text)
    return res
