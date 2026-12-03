"""Per-passage, per-atom truth labels from an LLM (README section 6.2). One call per passage covers ALL atoms of a pair.
Labels are about the CONDITION (the quoted phrase), not about overall relevance and not about whether it is a requirement or an
exclusion: roles are applied later by the AST. Anything unparseable becomes UNKNOWN (never FALSE)."""
from __future__ import annotations

import json
import re
from typing import Mapping, Sequence

from structir.llm.batch import run_prompts
from structir.llm.cache import SqliteCache
from structir.schemas.ast import Tri

PROMPT_VERSION = "judge_v1"
MAX_PASSAGE_CHARS = 4000

TEMPLATE = """[{version}] You are judging a document passage against conditions taken from a search instruction.

Full instruction (for context only):
\"\"\"{instruction}\"\"\"

Conditions (quoted phrases from the instruction):
{conditions}

Passage:
<<<
{passage}
>>>

For EACH condition, decide whether the passage satisfies the condition as the phrase is used in the instruction:
- "true": the passage clearly matches it (what the phrase describes is present, discussed or applies).
- "false": the passage clearly does NOT match it (it is about something else, or clearly lacks / contradicts what the phrase describes).
- "unknown": the passage is too short or vague to tell.
Judge only the condition itself. Do not judge overall relevance, and do not treat a condition as a requirement or as an exclusion.
Follow the verb in the phrase: "discuss" needs substantive discussion; "mention" is satisfied by a mention; a date, place or entity condition is satisfied only if the passage supports it.
Reply with ONLY a JSON object mapping each condition id to "true", "false" or "unknown", for example: {{"c1": "true", "c2": "unknown"}}"""

_LABEL = {"true": Tri.TRUE, "false": Tri.FALSE, "unknown": Tri.UNKNOWN}


def build_prompt(instruction: str, atoms: Sequence[tuple[str, str]], passage: str) -> str:
    conds = "\n".join(f'- {aid}: "{quote}"' for aid, quote in atoms)
    return TEMPLATE.format(version=PROMPT_VERSION, instruction=instruction, conditions=conds, passage=passage[:MAX_PASSAGE_CHARS])


def parse_labels(text: str, atom_ids: Sequence[str]) -> tuple[dict[str, Tri], dict]:
    """-> (labels for every atom id, diagnostics). Unparseable / missing / unrecognised values become UNKNOWN."""
    diag = {"parsed": False, "missing": 0, "bad_value": 0}
    out = {a: Tri.UNKNOWN for a in atom_ids}
    m = re.search(r"\{.*\}", text, flags=re.S)
    if not m:
        return out, diag
    try:
        obj = json.loads(m.group())
    except json.JSONDecodeError:
        return out, diag
    if not isinstance(obj, dict):
        return out, diag
    diag["parsed"] = True
    for a in atom_ids:
        if a not in obj:
            diag["missing"] += 1
            continue
        v = _LABEL.get(str(obj[a]).strip().lower())
        if v is None:
            diag["bad_value"] += 1
        else:
            out[a] = v
    return out, diag


def label_passages(client, cache: SqliteCache | None, instruction: str, atoms: Sequence[tuple[str, str]],
                   passages: Mapping[str, str], workers: int = 8, progress=None) -> tuple[dict[str, dict[str, Tri]], dict]:
    ids = list(passages)
    prompts = [build_prompt(instruction, atoms, passages[d]) for d in ids]
    results = run_prompts(client, prompts, cache, workers=workers, max_tokens=200, temperature=0.0, progress=progress)
    labels, stats = {}, {"passages": len(ids), "cached": 0, "errors": 0, "unparsed": 0, "missing": 0, "bad_value": 0}
    atom_ids = [a for a, _ in atoms]
    for d, r in zip(ids, results):
        stats["cached"] += r.cached
        if r.text is None:
            stats["errors"] += 1
            labels[d] = {a: Tri.UNKNOWN for a in atom_ids}
            continue
        labels[d], diag = parse_labels(r.text, atom_ids)
        stats["unparsed"] += not diag["parsed"]
        stats["missing"] += diag["missing"]
        stats["bad_value"] += diag["bad_value"]
    return labels, stats
