"""Label every passage in each pair's fixed pool against that pair's atoms (the expensive step: one call per passage).

  python scripts/label_evidence.py --raw data/raw --task news21 --structure data/intermediate/parsed_P1.jsonl --model <MODEL_ID> --out data/intermediate/evidence_P1_news21.jsonl --dry-run
Resumable (sqlite cache); a failed or unparseable call becomes UNKNOWN, never FALSE. --limit-pairs N for a trial. UNTESTED against the live API."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from structir.datasets.followir import load_followir_v1
from structir.evidence.labeling import label_pair, plan_pair
from structir.llm.cache import SqliteCache
from structir.schemas.need import need_from_dict


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--task", required=True, choices=["robust04", "core17", "news21"])
    ap.add_argument("--structure", required=True, help="compiled JSONL (human gold or parser output)")
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache", default="data/intermediate/llm_cache.db")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit-pairs", type=int)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    ds = load_followir_v1(Path(a.raw) / "eval_mteb1.7.27" / a.task, a.task)
    recs = [r for r in map(json.loads, filter(str.strip, open(a.structure, encoding="utf-8"))) if r["pair_id"].startswith(a.task + "/")]
    recs = recs[: a.limit_pairs]
    if not recs:
        print(f"no records for task {a.task} in {a.structure}"); return 1
    if a.dry_run:
        n = chars = 0
        for r in recs:
            prompts = plan_pair(ds.topic(r["pair_id"].split("/", 1)[1]), ds.corpus, need_from_dict(r["need"]))
            n += len(prompts); chars += sum(map(len, prompts))
        print(f"DRY RUN {a.task}: {len(recs)} pairs -> {n:,} calls, approx input tokens {chars // 4:,} (chars/4; real tokenisation differs)")
        return 0
    from structir.llm.client import AnthropicClient
    client, cache = AnthropicClient(a.model), SqliteCache(a.cache)
    totals = {"passages": 0, "cached": 0, "errors": 0, "unparsed": 0, "missing": 0, "bad_value": 0}
    with open(a.out, "w", encoding="utf-8") as f:
        for i, r in enumerate(recs, 1):
            rows, st = label_pair(client, cache, ds.topic(r["pair_id"].split("/", 1)[1]), ds.corpus, need_from_dict(r["need"]), a.workers)
            for row in rows:
                row["pair_id"] = f"{a.task}/{row['pair_id']}"      # same ids as the structure files
                f.write(json.dumps(row) + "\n")
            f.flush()
            for k in totals:
                totals[k] += st[k]
            print(f"[{i}/{len(recs)}] {r['pair_id']}: {st}", flush=True)
    print("TOTAL", totals)
    return 0


if __name__ == "__main__":
    sys.exit(main())
