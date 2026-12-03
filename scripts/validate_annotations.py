"""Validate and compile annotation YAML.  python scripts/validate_annotations.py --pairs <pairs.jsonl> --file A1.yaml [--out A1.compiled.jsonl]
Prints one line per pair (OK / TODO / the exact problems). Compiled output (InformationNeed JSON, with char spans) is only
written for pairs that validate. Exit code 1 if any non-todo pair has errors."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from structir.annotation.yaml_format import STATUSES, compile_annotation
from structir.schemas.need import need_to_dict


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", required=True)
    ap.add_argument("--file", required=True)
    ap.add_argument("--out")
    a = ap.parse_args()
    pairs = {p["pair_id"]: p for p in map(json.loads, open(a.pairs, encoding="utf-8")) if p}
    docs = [d for d in yaml.safe_load_all(open(a.file, encoding="utf-8")) if d]
    seen, bad, ok, todo, compiled = set(), 0, 0, 0, []
    for d in docs:
        pid = d.get("pair_id")
        if pid not in pairs:
            print(f"?? unknown pair_id {pid!r}"); bad += 1; continue
        if pid in seen:
            print(f"!! {pid}: duplicated in file"); bad += 1; continue
        seen.add(pid)
        if d.get("status", "todo") not in STATUSES:
            print(f"!! {pid}: status must be one of {STATUSES}"); bad += 1; continue
        if d.get("status", "todo") == "todo":
            print(f"-- {pid}: todo"); todo += 1; continue
        need, errs, extras = compile_annotation(d, pairs[pid])
        if errs:
            bad += 1
            print(f"!! {pid}: {len(errs)} problem(s)")
            for e in errs:
                print(f"     - {e}")
        else:
            ok += 1
            n_edit = sum(1 for x in extras["atoms"] if x["in_edit"])
            print(f"OK {pid}: {len(extras['atoms'])} atoms ({n_edit} inside the edited text), status={d['status']}")
            compiled.append({"pair_id": pid, "annotator_id": str(d.get("annotator_id")), "need": need_to_dict(need),
                             "atoms": extras["atoms"], "file_status": d["status"]})
    missing = sorted(set(pairs) - seen)
    if missing:
        print(f"?? pairs missing from the file: {missing}")
    print(f"\nSUMMARY: ok={ok} todo={todo} with-errors={bad} missing={len(missing)}")
    if a.out:
        Path(a.out).write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in compiled) + ("\n" if compiled else ""), encoding="utf-8")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
