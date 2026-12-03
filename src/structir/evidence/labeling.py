"""Label every passage of a pair's fixed pool against that pair's atoms (one LLM call per passage)."""
from __future__ import annotations

from structir.datasets.pairs import PairedTopic
from structir.evidence.llm_judge import build_prompt, label_passages
from structir.schemas.need import InformationNeed


def pair_atoms(need: InformationNeed) -> list[tuple[str, str]]:
    return [(a.id, a.evidence_quote or a.text) for a in need.atoms()]


def plan_pair(topic: PairedTopic, corpus: dict, need: InformationNeed) -> list[str]:
    """Prompts that WOULD be sent (used for dry runs / cost estimates)."""
    atoms = pair_atoms(need)
    return [build_prompt(topic.instruction_changed, atoms, corpus[d]) for d in topic.pool] if atoms else []


def label_pair(client, cache, topic: PairedTopic, corpus: dict, need: InformationNeed, workers: int = 8, progress=None):
    atoms = pair_atoms(need)
    if not atoms:
        return [], {"passages": 0, "cached": 0, "errors": 0, "unparsed": 0, "missing": 0, "bad_value": 0}
    labels, stats = label_passages(client, cache, topic.instruction_changed, atoms, {d: corpus[d] for d in topic.pool}, workers, progress)
    rows = [{"pair_id": f"{topic.pair_id}", "doc_id": d, "labels": {a: v.value for a, v in labels[d].items()}} for d in topic.pool]
    return rows, stats
