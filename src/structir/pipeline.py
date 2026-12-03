"""Smoke pipeline: rank a fixed pool per instruction variant, evaluate, and write the run-artifact contract
(README §9.1). Evidence here is the ORACLE hand-labelled table from the synthetic set -- plumbing only."""
from __future__ import annotations

import json
import shutil
from dataclasses import asdict
from pathlib import Path

import yaml

from structir.datasets import synthetic as syn
from structir.datasets.pairs import PairedDataset, PairedTopic, validate_dataset
from structir.evaluation.ir_metrics import average_precision, ndcg_at_k
from structir.evaluation.pmrr import p_mrr
from structir.retrieval.bm25 import bm25_scores
from structir.reranking.transparent import ROLE_SETS, Weights, score_pool
from structir.schemas import ast as A
from structir.schemas.validation import SchemaError, validate_need
from structir.utils.hashing import sha256_json
from structir.utils.provenance import environment_info, git_info, package_versions
from structir.utils.seed import set_seed

METHODS = {
    "B0_bm25_query": None,
    "B2_bm25_query_plus_instruction": None,
    "A0_topic": "topic",
    "A1_topic_must": "topic+must",
    "A2_topic_must_not": "topic+must_not",
    "A3_topic_must_must_not": "topic+must+must_not",
    "A4_full": "full",
}


def need_to_dict(need) -> dict:
    return {"schema_version": need.schema_version, "topic": need.topic,
            "must": [A.to_dict(r) for r in need.must], "must_not": [A.to_dict(r) for r in need.must_not],
            "conditional": [A.to_dict(r) for r in need.conditional], "ambiguities": list(need.ambiguities),
            "source": dict(need.source), "annotation_status": need.annotation_status}


def rank_topic(topic: PairedTopic, variant: str, corpus, method: str, weights: Weights, unknown_value: float):
    pool = {d: corpus[d] for d in topic.pool}
    instr = topic.instruction(variant)
    trace: dict = {}
    if method == "B0_bm25_query":
        return bm25_scores(topic.query, pool), trace
    if method == "B2_bm25_query_plus_instruction":
        return bm25_scores(topic.query + " " + instr, pool), trace
    roles = ROLE_SETS[METHODS[method]]
    need = syn.gold_need(topic.pair_id, variant)  # P3 ORACLE structure (diagnostic upper bound)
    try:
        validate_need(need, instr)
    except SchemaError as e:  # README §6.5 fail-safe: fall back to the full-instruction baseline
        trace["fallback"] = str(e)
        return bm25_scores(topic.query + " " + instr, pool), trace
    topical = bm25_scores(need.topic, pool)
    scores = score_pool(topical, need, syn.EVIDENCE, roles, weights, unknown_value)
    trace["need"] = need_to_dict(need)
    trace["evidence"] = {d: {a: v.value for a, v in syn.EVIDENCE[d].items()} for d in topic.pool}
    return scores, trace


def run_method(ds: PairedDataset, method: str, weights: Weights = Weights(), unknown_value: float = 0.0):
    runs, traces = {}, {}
    for t in ds.topics:
        for v in ("og", "changed"):
            runs[t.run_id(v)], traces[t.run_id(v)] = rank_topic(t, v, ds.corpus, method, weights, unknown_value)
    return runs, traces


def evaluate(ds: PairedDataset, runs, tie_break: str = "doc_id_desc") -> dict:
    og = {t.pair_id: runs[t.run_id("og")] for t in ds.topics}
    ch = {t.pair_id: runs[t.run_id("changed")] for t in ds.topics}
    pm = p_mrr(og, ch, {t.pair_id: t.changed_docs for t in ds.topics}, tie_break)
    per_topic = []
    for t in ds.topics:
        row = {"pair_id": t.pair_id, "p_mrr": pm["per_query"].get(t.pair_id)}
        for v in ("og", "changed"):
            r = runs[t.run_id(v)]
            row[f"ap_{v}"] = average_precision(t.qrels(v), r)
            row[f"ndcg5_{v}"] = ndcg_at_k(t.qrels(v), r, 5)
        # "Paper-protocol" score: ORIGINAL-instruction ranking scored against the CHANGED qrels. For BM25 this reproduces
        # FollowIR Table 2's standard-metric column on all three datasets (audit section 12); it is NOT the score the paper
        # text describes (original qrels). Reported separately and labelled so the two are never confused.
        row["ap_og_on_changed_qrels"] = average_precision(t.qrels("changed"), runs[t.run_id("og")])
        row["ndcg5_og_on_changed_qrels"] = ndcg_at_k(t.qrels("changed"), runs[t.run_id("og")], 5)
        per_topic.append(row)
    n = len(per_topic)
    mean = lambda k: sum(r[k] for r in per_topic) / n  # noqa: E731
    return {"p_mrr": pm["p_mrr"], "n_pairs": n, "n_changed_instances": pm["n_instances"],
            "tie_break": tie_break, "map_og": mean("ap_og"), "ndcg5_og": mean("ndcg5_og"),
            "map_changed": mean("ap_changed"), "ndcg5_changed": mean("ndcg5_changed"),
            "map_og_on_changed_qrels": mean("ap_og_on_changed_qrels"), "ndcg5_og_on_changed_qrels": mean("ndcg5_og_on_changed_qrels"),
            "_per_topic": per_topic, "_details": pm["details"]}


def trec_lines(runs, tag: str) -> list[str]:
    lines = []
    for qid in sorted(runs):
        ordered = sorted(runs[qid].items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
        for rank, (d, s) in enumerate(ordered, start=1):
            lines.append(f"{qid} Q0 {d} {rank} {s:.10f} {tag}")
    return lines


SYNTH_WARNING = "SYNTHETIC SMOKE RUN: oracle structure/evidence where used. Not a FollowIR result."


def write_run(out_dir: Path, ds: PairedDataset, method: str, config: dict, runs, traces, metrics,
              seed: int, repo_dir: Path, warning: str | None = None, extra_manifest: dict | None = None) -> None:
    final_dir = out_dir
    if final_dir.exists():
        raise FileExistsError(f"refusing to overwrite existing run: {final_dir}")
    # Write into a sibling .partial folder and rename at the end, so a crash mid-write never leaves a
    # half-written run that blocks reruns (or that could be mistaken for a finished run).
    out_dir = final_dir.with_name(final_dir.name + ".partial")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    (out_dir / "config_resolved.yaml").write_text(yaml.safe_dump(config, sort_keys=True))
    pools = {t.pair_id: list(t.pool) for t in ds.topics}
    manifest = {
        **git_info(repo_dir), **environment_info(), "seed": seed, "method": method,
        "dataset": ds.name, "dataset_provenance": dict(ds.provenance),
        "dataset_hash": (extra_manifest or {}).get("dataset_hash")
        or sha256_json({"corpus": ds.corpus, "topics": [asdict(t) for t in ds.topics]}),
        "candidate_pool_hash": sha256_json(pools), "model_revision": None,
        "metric_impl": "structir.evaluation (independent; fixture-checked against official MTEB 1.7.27/2.26.23 p-MRR)",
        "package_versions": package_versions(["structir", "pyyaml", "pytest", "pytrec_eval-terrier"]),
        "WARNING": warning or SYNTH_WARNING,
        **{k: v for k, v in (extra_manifest or {}).items() if k != "dataset_hash"},
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True))
    (out_dir / "predictions.trec").write_text("\n".join(trec_lines(runs, method)) + "\n")
    public = {k: v for k, v in metrics.items() if not k.startswith("_")}
    (out_dir / "metrics.json").write_text(json.dumps(public, indent=1, sort_keys=True))
    (out_dir / "per_topic.jsonl").write_text("\n".join(json.dumps(r, sort_keys=True) for r in metrics["_per_topic"]) + "\n")
    with open(out_dir / "parser_outputs.jsonl", "w") as fp, open(out_dir / "constraint_evidence.jsonl", "w") as fe:
        for qid, tr in sorted(traces.items()):
            if "need" in tr:
                fp.write(json.dumps({"run_id": qid, "need": tr["need"]}, sort_keys=True) + "\n")
                fe.write(json.dumps({"run_id": qid, "evidence": tr["evidence"]}, sort_keys=True) + "\n")
    (out_dir / "errors.log").write_text("\n".join(f"{q}: {t['fallback']}" for q, t in traces.items() if "fallback" in t))
    out_dir.rename(final_dir)
