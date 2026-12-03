"""P1 prompted parser over a pairs file -> compiled structures (same format as validate_annotations.py output).

  export ANTHROPIC_API_KEY=...        (Windows cmd: set ANTHROPIC_API_KEY=...)   never paste keys into chat or commit them
  python scripts/run_parser.py --pairs data/intermediate/all_pairs/pairs.jsonl --model <MODEL_ID> --out data/intermediate/parsed_P1.jsonl --dry-run
  python scripts/run_parser.py ... (without --dry-run)

All 104 pairs: python scripts/make_pilot_kit.py --raw data/raw --out data/intermediate/all_pairs --n 104
Responses are cached (sqlite): an interrupted run resumes for free; re-runs cost nothing. UNTESTED against the live API (no key in the dev sandbox).
Temperature 0. Prompt version and model are recorded in the report. Do not tune the prompt on the annotated pilot pairs."""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from structir.llm.cache import SqliteCache
from structir.parsing import llm_parser as P
from structir.schemas.need import need_to_dict


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", required=True)
    ap.add_argument("--model", required=True, help="model id from your provider (not defaulted on purpose)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache", default="data/intermediate/llm_cache.db")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    pairs = [json.loads(l) for l in open(a.pairs, encoding="utf-8") if l.strip()][: a.limit]
    if a.dry_run:
        prompts = [P.build_prompt(p["query"], p["instruction_changed"]) for p in pairs]
        print(f"DRY RUN: {len(pairs)} pairs -> {len(prompts)} calls (+ up to {len(prompts)} repair calls); "
              f"approx input tokens {sum(len(x) for x in prompts) // 4:,}; prompt version {P.prompt_version()}\n--- first prompt (tail) ---\n{prompts[0][-700:]}")
        return 0
    from structir.llm.client import AnthropicClient
    client = AnthropicClient(a.model)
    Path(a.cache).parent.mkdir(parents=True, exist_ok=True)
    cache = SqliteCache(a.cache)
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        results = list(ex.map(lambda p: P.parse_pair(client, cache, p), pairs))
    ok = [r for r in results if r.need is not None]
    with open(a.out, "w", encoding="utf-8") as f:
        for r in ok:
            f.write(json.dumps({"pair_id": r.pair_id, "annotator_id": r.need.source.get("annotator_id"), "need": need_to_dict(r.need),
                                "atoms": r.atoms, "file_status": "machine"}, ensure_ascii=False) + "\n")
    report = {"model": a.model, "prompt_version": P.prompt_version(), "pairs": len(pairs), "parsed": len(ok),
              "repaired": sum(r.repaired for r in ok), "failed": len(results) - len(ok),
              "failures": [{"pair_id": r.pair_id, "errors": r.errors[:3]} for r in results if r.need is None]}
    Path(a.out).with_suffix(".report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k != "failures"}), f"-> {a.out}")
    for f in report["failures"][:10]:
        print("FAILED", f["pair_id"], f["errors"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
