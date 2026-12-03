"""FollowIR-train inputs for scripts/fit_weights.py, made with the SAME local LLM as the test runs (vLLM server must be running).

  # 1) P1 parse of the 1,277 train instructions (~1-2 min on an H200 with a 7B model)
  python scripts/gpu/prepare_train_local.py parse --model Qwen/Qwen2.5-7B-Instruct --out data/intermediate/structure_train_P1.jsonl
  # 2) E2 judge of the 1,776 train documents against a structure file (~2-4 min)
  python scripts/gpu/prepare_train_local.py judge --model Qwen/Qwen2.5-7B-Instruct \
         --structure data/intermediate/structure_train_P1.jsonl --out data/intermediate/evidence_train_E2_P1.jsonl
  #    and for the P0+ structures (made on CPU by fit_weights.py --dump-structure):
  python scripts/gpu/prepare_train_local.py judge --model Qwen/Qwen2.5-7B-Instruct \
         --structure data/intermediate/structure_train_p0plus.jsonl --out data/intermediate/evidence_train_E2_p0plus.jsonl

Ids match fit_weights.py: pair_id "train/<id>", doc_id "t<row index>". Same prompts (parser_v1, judge_v1) and cache as the test runs.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
from fit_weights import TRAIN, load_train  # noqa: E402

from structir.annotation.yaml_format import normalize_ws  # noqa: E402
from structir.llm.cache import SqliteCache  # noqa: E402
from structir.llm.client import OpenAICompatClient  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["parse", "judge"])
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", default="http://localhost:8000/v1")
    ap.add_argument("--train", default=TRAIN)
    ap.add_argument("--structure")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache", default="data/intermediate/llm_cache.db")
    ap.add_argument("--workers", type=int, default=64)
    a = ap.parse_args()
    rows = load_train(a.train)
    client = OpenAICompatClient(a.model, a.base_url)
    Path(a.cache).parent.mkdir(parents=True, exist_ok=True)
    cache = SqliteCache(a.cache)

    if a.step == "parse":
        from structir.parsing import llm_parser as P
        from structir.schemas.need import need_to_dict
        uniq = {}
        for r in rows:
            uniq.setdefault(r["pair_id"], {"pair_id": r["pair_id"], "query": r["query"], "instruction_changed": normalize_ws(r["instruction"])})
        items = list(uniq.values())
        def one(p):
            # 2026-12-03: an exception inside compile_annotation (e.g. a string "nth") for ONE item used to abort the
            # whole map; it now counts as a failed parse for that item only, like any other unparseable output.
            try:
                return P.parse_pair(client, cache, p, annotator_id=f"P1/{client.name}")
            except Exception as e:  # noqa: BLE001
                return e
        with ThreadPoolExecutor(max_workers=a.workers) as ex:
            res = list(ex.map(one, items))
        exc = [(p["pair_id"], f"{type(r).__name__}: {r}") for p, r in zip(items, res) if isinstance(r, Exception)]
        for pid, msg in exc:
            print(f"EXCEPTION (counted as failed parse) {pid}: {msg}")
        ok = 0
        with open(a.out, "w", encoding="utf-8") as f:
            for p, r in zip(items, res):
                if not isinstance(r, Exception) and r.need is not None:
                    ok += 1
                    f.write(json.dumps({"pair_id": p["pair_id"], "variant": "changed", "need": need_to_dict(r.need)}, ensure_ascii=False) + "\n")
        print(f"parsed {ok}/{len(items)} train instructions ({len(exc)} raised exceptions) -> {a.out}")
        return 0

    from structir.evidence.llm_judge import build_prompt, parse_labels
    from structir.llm.batch import run_prompts
    from structir.schemas.need import need_from_dict
    quotes = {}
    for l in open(a.structure, encoding="utf-8"):
        if l.strip():
            rec = json.loads(l)
            quotes[rec["pair_id"]] = sorted({x.evidence_quote or x.text for x in need_from_dict(rec["need"]).atoms()})
    jobs = [(r, [(f"c{k + 1}", q) for k, q in enumerate(quotes[r["pair_id"]])]) for r in rows if quotes.get(r["pair_id"])]
    prompts = [build_prompt(r["instruction"], atoms, r["document"]) for r, atoms in jobs]
    results = run_prompts(client, prompts, cache, workers=a.workers, max_tokens=200, temperature=0.0)
    counts = Counter()
    with open(a.out, "w", encoding="utf-8") as f:
        for (r, atoms), res in zip(jobs, results):
            lab = parse_labels(res.text, [c for c, _ in atoms])[0] if res.text else {c: None for c, _ in atoms}
            out = {q: (lab[c].value if lab[c] is not None else "unknown") for c, q in atoms}
            counts.update(out.values())
            f.write(json.dumps({"pair_id": r["pair_id"], "doc_id": r["doc_id"], "labels": out}, ensure_ascii=False) + "\n")
    print(f"judged {len(jobs)} train documents, labels {dict(counts)} -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
