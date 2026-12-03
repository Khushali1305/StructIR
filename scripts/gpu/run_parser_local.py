"""P1 parser with a LOCAL open-weights LLM (vLLM, OpenAI-compatible) over all 104 pairs, BOTH instruction variants.

  vllm serve Qwen/Qwen2.5-14B-Instruct --max-model-len 8192 &          # wait until "Application startup complete"
  python scripts/gpu/run_parser_local.py --model Qwen/Qwen2.5-14B-Instruct --out data/intermediate/structure_P1.jsonl

Output = the structure format read by scripts/run_structir.py --parser file (one record per pair and variant).
Prompt: prompts/parser_v1.txt with SYNTHETIC few-shot examples only (never test pairs). Temperature 0, one repair round.
A variant whose output fails validation is left out; run_structir then falls back to B2 for it (README §6.5) and logs it.
"""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from structir.annotation.yaml_format import normalize_ws
from structir.datasets.followir import load_followir_v1
from structir.llm.cache import SqliteCache
from structir.llm.client import OpenAICompatClient
from structir.parsing import llm_parser as P
from structir.schemas.need import need_to_dict


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--tasks", nargs="+", default=["robust04", "core17", "news21"])
    ap.add_argument("--model", required=True, help="the model name vLLM is serving")
    ap.add_argument("--base-url", default="http://localhost:8000/v1")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache", default="data/intermediate/llm_cache.db")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--limit", type=int, help="first N pairs per task (trial run)")
    a = ap.parse_args()

    items = []
    for task in a.tasks:
        ds = load_followir_v1(Path(a.raw) / "eval_mteb1.7.27" / task, task)
        for t in ds.topics[: a.limit]:
            for v in ("og", "changed"):
                # compile_annotation reads `instruction_changed`; we pass the variant's own text there.
                items.append((v, {"pair_id": f"{task}/{t.pair_id}", "query": t.query,
                                  "instruction_changed": normalize_ws(t.instruction(v))}))
    client = OpenAICompatClient(a.model, a.base_url)
    Path(a.cache).parent.mkdir(parents=True, exist_ok=True)
    cache = SqliteCache(a.cache)
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        results = list(ex.map(lambda it: P.parse_pair(client, cache, it[1], annotator_id=f"P1/{client.name}"), items))
    ok = fail = 0
    failures = []
    with open(a.out, "w", encoding="utf-8") as f:
        for (v, pair), r in zip(items, results):
            if r.need is None:
                fail += 1
                failures.append({"pair_id": pair["pair_id"], "variant": v, "errors": r.errors[:3]})
                continue
            ok += 1
            f.write(json.dumps({"pair_id": pair["pair_id"], "variant": v, "need": need_to_dict(r.need), "atoms": r.atoms,
                                "repaired": r.repaired}, ensure_ascii=False) + "\n")
    report = {"model": a.model, "prompt_version": P.prompt_version(), "instances": len(items), "parsed": ok, "failed": fail,
              "repaired": sum(r.repaired for r in results if r.need is not None), "failures": failures}
    Path(a.out).with_suffix(".report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k != "failures"}), "->", a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
