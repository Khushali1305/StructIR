"""Generate tests/fixtures/pmrr_official_fixture.json by EXECUTING the official MTEB p-MRR code.

Usage (sources obtained with `pip download mteb==1.7.27 --no-deps --no-binary :all:` and
`pip download mteb --no-deps`, then unpacked):
  python scripts/make_pmrr_fixture.py --mteb1 <.../mteb-1.7.27/mteb/evaluation/evaluators/utils.py> \
      --mteb2 <.../mteb/_evaluators/retrieval_metrics.py>
The official functions are extracted verbatim from the source files via `ast` and exec'd; nothing is re-typed.
"""
from __future__ import annotations

import argparse
import ast
import json
import logging
import random
from pathlib import Path
from typing import List, Tuple

import pandas as pd

from structir.utils.hashing import sha256_file


def load_functions(path: str, names: list[str]) -> dict:
    src = Path(path).read_text()
    tree = ast.parse(src)
    ns: dict = {"pd": pd, "logger": logging.getLogger("official"), "Tuple": Tuple, "List": List}
    ns["__builtins__"] = __builtins__
    # make `from __future__` style annotations harmless
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            exec(compile("from __future__ import annotations\n" + ast.get_source_segment(src, node), path, "exec"), ns)
    missing = [n for n in names if n not in ns]
    assert not missing, f"not found in {path}: {missing}"
    return ns


def make_cases(seed: int = 0) -> list[dict]:
    rnd = random.Random(seed)
    cases = []
    # hand-written: no ties
    cases.append({"name": "no_ties_move_up_and_down",
                  "og": {"q1": {"a": 5.0, "b": 4.0, "c": 3.0, "d": 2.0}},
                  "new": {"q1": {"a": 1.0, "b": 4.5, "c": 3.0, "d": 6.0}},
                  "changed": {"q1": ["a", "d"]}})
    # ties in the changed run (tie-break policy matters)
    cases.append({"name": "ties_in_new_run",
                  "og": {"q1": {"a": 3.0, "b": 2.0, "c": 1.0}},
                  "new": {"q1": {"c": 1.0, "b": 1.0, "a": 1.0}},
                  "changed": {"q1": ["a", "b"]}})
    # doc missing from the new run => rank len+1, score 0
    cases.append({"name": "missing_doc_in_new_run",
                  "og": {"q1": {"a": 3.0, "b": 2.0, "c": 1.0}},
                  "new": {"q1": {"b": 2.0, "c": 1.0}},
                  "changed": {"q1": ["a"]}})
    for i in range(4):
        docs = [f"d{j}" for j in range(12)]
        og = {"q1": {d: float(rnd.randint(0, 5)) for d in docs}, "q2": {d: rnd.random() for d in docs}}
        new = {"q1": {d: float(rnd.randint(0, 5)) for d in docs}, "q2": {d: rnd.random() for d in docs}}
        changed = {"q1": rnd.sample(docs, 3), "q2": rnd.sample(docs, 2)}
        cases.append({"name": f"random_{i}", "og": og, "new": new, "changed": changed})
    return cases


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mteb1", required=True)
    ap.add_argument("--mteb2", required=True)
    ap.add_argument("--out", default="tests/fixtures/pmrr_official_fixture.json")
    a = ap.parse_args()

    f1 = load_functions(a.mteb1, ["get_rank_from_dict", "rank_score", "evaluate_change"])
    f2 = load_functions(a.mteb2, ["get_rank_from_dict", "rank_score", "calculate_pmrr"])
    out = {
        "provenance": {
            "mteb_1.7.27_file": "mteb/evaluation/evaluators/utils.py", "mteb_1.7.27_sha256": sha256_file(a.mteb1),
            "mteb_2.26.23_file": "mteb/_evaluators/retrieval_metrics.py", "mteb_2.26.23_sha256": sha256_file(a.mteb2),
            "method": "official functions extracted via ast and exec'd; see scripts/make_pmrr_fixture.py",
        },
        "cases": [],
    }
    for c in make_cases():
        v1 = f1["evaluate_change"](c["og"], c["new"], c["changed"])["p-MRR"]
        og2 = {f"{q}-og": r for q, r in c["og"].items()}
        new2 = {f"{q}-changed": r for q, r in c["new"].items()}
        v2 = f2["calculate_pmrr"](og2, new2, c["changed"])
        out["cases"].append({**c, "expected_v1_7_27": float(v1), "expected_v2_26_23": float(v2)})
    Path(a.out).write_text(json.dumps(out, indent=1))  # NOT sort_keys: dict order matters for the 1.7.27 tie-break
    for c in out["cases"]:
        print(f'{c["name"]:28s} v1={c["expected_v1_7_27"]:+.6f} v2={c["expected_v2_26_23"]:+.6f}')


if __name__ == "__main__":
    main()
