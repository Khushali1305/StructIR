"""Sample the annotation pilot from the REAL FollowIR instruction pairs and write the annotation kit.

  python scripts/make_pilot_kit.py --raw data/raw --out data/annotations/pilot_v0.1 --n 12 --seed 0 --annotators A1

Sampling: proportional allocation of --n across Robust04/Core17/News21 (largest remainder), then within each task a
seeded round-robin over edit kinds (pure-append vs rewritten-in-place) so both kinds appear. Complexity is NOT measured
directly; edit kind is the only stratifier besides the dataset. Deterministic given --seed. Writes:
  pairs.jsonl     one line per sampled pair (instructions are whitespace-collapsed; edit_regions are char spans of the CHANGED text)
  sampling.json   how the sample was drawn
  <ID>.yaml       one annotation template per annotator (multi-document YAML; the instruction text is in comments)
The kit contains instruction text from the FollowIR release: keep it local (gitignored), do not redistribute.
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from structir.annotation.yaml_format import edit_kind, edit_regions, normalize_ws

TASKS = ("robust04", "core17", "news21")


def allocate(n: int, sizes: dict[str, int]) -> dict[str, int]:
    tot = sum(sizes.values())
    raw = {t: n * s / tot for t, s in sizes.items()}
    out = {t: int(v) for t, v in raw.items()}
    for t in sorted(raw, key=lambda t: raw[t] - out[t], reverse=True)[: n - sum(out.values())]:
        out[t] += 1
    return out


def marked(ch: str, regions) -> str:
    out, last = [], 0
    for s, e in regions:
        out += [ch[last:s], "[[", ch[s:e], "]]"]
        last = e
    out.append(ch[last:])
    return "".join(out)


def template(pair: dict, annotator: str) -> str:
    wrap = lambda s: "\n".join("#   " + ln for ln in __import__("textwrap").wrap(s, 100)) or "#   (empty)"  # noqa: E731
    return (f"# ===== {pair['pair_id']} =====   (edit kind: {pair['edit_kind']})\n"
            f"# QUERY: {pair['query']}\n# ORIGINAL INSTRUCTION:\n{wrap(pair['instruction_og'])}\n"
            f"# CHANGED INSTRUCTION  <- annotate THIS text. [[double brackets]] mark text that is new/rewritten vs the original.\n"
            f"# (do not type the [[ ]] markers inside quotes; copy the words only)\n{wrap(marked(pair['instruction_changed'], pair['edit_regions']))}\n"
            f"pair_id: {pair['pair_id']}\nannotator_id: {annotator}\nstatus: todo        # change to draft/final when you start/finish\n"
            f"atoms: []           # - {{id: a1, quote: \"verbatim words\", role: MUST|MUST_NOT|CONDITION}}\n"
            f"rules: []           # OR/AND/ONLY_IF/IMPLIES/EXCEPTION, see docs/annotation_guidelines.md\n"
            f"ambiguities: []\nnotes: \"\"\n---\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--out", default="data/annotations/pilot_v0.1")
    ap.add_argument("--n", type=int, default=12)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--annotators", nargs="+", default=["A1"])
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    pools: dict[str, list[dict]] = {}
    for t in TASKS:
        rows = []
        for line in open(Path(a.raw) / "eval_mteb1.7.27" / t / "queries.jsonl", encoding="utf-8"):
            q = json.loads(line)
            og, ch = normalize_ws(q["instruction_og"]), normalize_ws(q["instruction_changed"])
            rows.append({"pair_id": f"{t}/{q['_id']}", "task": t, "qid": str(q["_id"]), "query": q["text"],
                         "instruction_og": og, "instruction_changed": ch, "edit_kind": edit_kind(og, ch),
                         "edit_regions": edit_regions(og, ch)})
        pools[t] = rows
    alloc = allocate(a.n, {t: len(r) for t, r in pools.items()})
    chosen: list[dict] = []
    for t, rows in pools.items():
        groups = {k: [r for r in rows if r["edit_kind"] == k] for k in ("append", "in_place")}
        for g in groups.values():
            rnd.shuffle(g)
        picked: list[dict] = []
        while len(picked) < alloc[t]:
            for k in ("in_place", "append"):          # prefer the harder (rewritten) kind first
                if groups[k] and len(picked) < alloc[t]:
                    picked.append(groups[k].pop())
        chosen += picked
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "pairs.jsonl").write_text("\n".join(json.dumps(p, ensure_ascii=False) for p in chosen) + "\n", encoding="utf-8")
    (out / "sampling.json").write_text(json.dumps({"seed": a.seed, "n": a.n, "allocation": alloc,
                                                    "edit_kinds": {k: sum(p["edit_kind"] == k for p in chosen) for k in ("append", "in_place")},
                                                    "pair_ids": [p["pair_id"] for p in chosen]}, indent=1))
    for ann in a.annotators:
        (out / f"{ann}.yaml").write_text("".join(template(p, ann) for p in chosen), encoding="utf-8")
    print(f"wrote {len(chosen)} pairs to {out}  allocation={alloc}")


if __name__ == "__main__":
    main()
