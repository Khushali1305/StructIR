"""E2 evidence: a LOCAL LLM judges every pool passage against the atoms of a structure file (judge prompt judge_v1).

  vllm serve Qwen/Qwen2.5-14B-Instruct --max-model-len 8192 --enable-prefix-caching &
  python scripts/gpu/label_evidence_local.py --model Qwen/Qwen2.5-14B-Instruct \
      --structure data/intermediate/structure_p0plus.jsonl --out data/intermediate/evidence_E2_p0plus.jsonl

One call per passage covers all atoms of the pair (union over both variants). ~1000 calls per pair, 104 pairs.
Rows: {"pair_id": "task/qid", "doc_id": ..., "labels": {atom quote: "true"|"false"|"unknown"}}, read by
run_structir.py --evidence file. Resumable through the sqlite cache. Unparseable output becomes "unknown", never "false".
Try --limit-pairs 2 first and look at the TRUE/FALSE/UNKNOWN counts before the full run.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

from structir.datasets.followir import load_followir_v1
from structir.evidence.llm_judge import label_passages
from structir.llm.cache import SqliteCache
from structir.llm.client import OpenAICompatClient


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--structure", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", default="http://localhost:8000/v1")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache", default="data/intermediate/llm_cache.db")
    ap.add_argument("--workers", type=int, default=64, help="concurrent requests; vLLM batches them on the GPU")
    ap.add_argument("--tasks", nargs="+", default=["robust04", "core17", "news21"])
    ap.add_argument("--limit-pairs", type=int)
    a = ap.parse_args()

    quotes: dict[str, set[str]] = {}
    for line in open(a.structure, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            from structir.schemas.need import need_from_dict
            need = need_from_dict(r["need"])
            quotes.setdefault(r["pair_id"], set()).update(x.evidence_quote or x.text for x in need.atoms())
    client = OpenAICompatClient(a.model, a.base_url)
    Path(a.cache).parent.mkdir(parents=True, exist_ok=True)
    cache = SqliteCache(a.cache)
    totals = Counter()
    with open(a.out, "w", encoding="utf-8") as f:
        for task in a.tasks:
            ds = load_followir_v1(Path(a.raw) / "eval_mteb1.7.27" / task, task)
            for i, t in enumerate(ds.topics[: a.limit_pairs], 1):
                pid = f"{task}/{t.pair_id}"
                qs = sorted(quotes.get(pid, ()))
                if not qs:
                    continue
                atoms = [(f"c{k + 1}", q) for k, q in enumerate(qs)]
                t0 = time.time()
                labels, st = label_passages(client, cache, t.instruction("changed"), atoms, {d: ds.corpus[d] for d in t.pool}, a.workers)
                for d in t.pool:
                    lab = {q: labels[d][cid].value for cid, q in atoms}
                    totals.update(lab.values())
                    f.write(json.dumps({"pair_id": pid, "doc_id": d, "labels": lab}, ensure_ascii=False) + "\n")
                f.flush()
                print(f"[{task} {i}/{len(ds.topics)}] {pid}: {len(qs)} atoms, {st}, {time.time() - t0:.0f}s, running label counts {dict(totals)}", flush=True)
    print("DONE", dict(totals), "->", a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
