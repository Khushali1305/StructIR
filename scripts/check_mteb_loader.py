"""Run the REAL MTEB 1.7.27 instruction-retrieval data loader on your local FollowIR download and test
whether it swaps the original/changed qrels (audit item, docs/reproduction_audit.md section 7).

How: the two loader classes (HFDataLoader, HFDataLoaderInstructions) are extracted verbatim, via `ast`, from the
official mteb==1.7.27 sdist (checksum-verified against the audited artifact) and executed against
data/raw/eval_mteb1.7.27/<task>/ in the loader's own local-folder mode. Expected counts are computed
independently from the raw qrels files, so the verdict never trusts the loader's output.

Needs:  pip install datasets pandas pyarrow     (full `mteb` is NOT needed)
Run:    python scripts/check_mteb_loader.py --raw data/raw
        (fetches the sdist with `pip download` if --sdist is not given; or pass --sdist path/to/mteb-1.7.27.tar.gz)

Scope note: local-folder mode reads qrels_*/test.tsv; the HF mode reads the `qrels_og`/`qrels_changed` configs.
Both feed the same lines (load(): og_qrels_dict/changed_qrels_dict assignment) that are under test.
"""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import json
import logging
import os
import subprocess
import sys
import tarfile
import tempfile
import time
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

EXPECTED_SDIST_SHA256 = "5e73fd3f340461b0ce89f6b30b43157f0ceb76eaae3c1df3fcde981702189d6f"  # audited artifact
TASKS = ("robust04", "core17", "news21")
MEMBERS = {"AbsTaskRetrieval.py": "mteb-1.7.27/mteb/abstasks/AbsTaskRetrieval.py",
           "AbsTaskInstructionRetrieval.py": "mteb-1.7.27/mteb/abstasks/AbsTaskInstructionRetrieval.py"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def get_sdist(explicit: str | None, cache: Path) -> Path:
    if explicit:
        p = Path(explicit)
    else:
        cache.mkdir(parents=True, exist_ok=True)
        p = cache / "mteb-1.7.27.tar.gz"
        if not p.exists():
            subprocess.run([sys.executable, "-m", "pip", "download", "mteb==1.7.27", "--no-deps",
                            "--no-binary", ":all:", "-d", str(cache)], check=True)
    got = sha256(p)
    if got != EXPECTED_SDIST_SHA256:
        raise SystemExit(f"sdist sha256 mismatch: {got} != audited {EXPECTED_SDIST_SHA256}. Refusing to run.")
    return p


def load_classes(sdist: Path) -> tuple[type, type]:
    from datasets import Features, Value, load_dataset
    import tqdm

    ns: dict = {"os": os, "json": json, "logging": logging, "defaultdict": defaultdict, "time": time, "tqdm": tqdm,
                "Dict": Dict, "List": List, "Tuple": Tuple, "Features": Features, "Value": Value,
                "load_dataset": load_dataset, "logger": logging.getLogger("mteb127"), "__builtins__": __builtins__}
    with tarfile.open(sdist) as tf:
        srcs = {k: tf.extractfile(v).read().decode("utf-8") for k, v in MEMBERS.items()}
    for fname, cls in (("AbsTaskRetrieval.py", "HFDataLoader"), ("AbsTaskInstructionRetrieval.py", "HFDataLoaderInstructions")):
        tree = ast.parse(srcs[fname])
        node = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls)
        exec(compile("from __future__ import annotations\n" + ast.get_source_segment(srcs[fname], node), fname, "exec"), ns)
    return ns["HFDataLoader"], ns["HFDataLoaderInstructions"]


def count_rel_tsv(p: Path) -> tuple[int, int, str]:
    rel = rows = 0
    with open(p, encoding="utf-8", newline="") as f:
        header = f.readline().rstrip("\n")
        for r in csv.reader(f, delimiter="\t"):
            if len(r) >= 3:
                rows += 1
                rel += float(r[2]) > 0
    return rel, rows, header


def count_rel_jsonl(p: Path) -> int:
    n = 0
    with open(p, encoding="utf-8") as f:
        for line in f:
            n += json.loads(line)["score"] > 0
    return n


def count_rel_dict(d) -> int:
    return sum(v > 0 for q in d.values() for v in q.values())


def check_task(folder: Path, loader_cls: type) -> dict:
    res: dict = {"folder": str(folder)}
    og_rel, og_rows, og_hdr = count_rel_tsv(folder / "qrels_og" / "test.tsv")
    ch_rel, ch_rows, ch_hdr = count_rel_tsv(folder / "qrels_changed" / "test.tsv")
    res["files"] = {"tsv_og_relevant": og_rel, "tsv_changed_relevant": ch_rel, "tsv_header_og": og_hdr,
                    "jsonl_og_relevant": count_rel_jsonl(folder / "qrels_og" / "test.jsonl"),
                    "jsonl_changed_relevant": count_rel_jsonl(folder / "qrels_changed" / "test.jsonl")}
    loader = loader_cls(data_folder=str(folder))
    loader.top_ranked_file = str(folder / "top_ranked.jsonl")  # attribute is read by the loader but never set in __init__
    corpus, queries, og, ch, top = loader.load("test")
    l_og, l_ch = count_rel_dict(og), count_rel_dict(ch)
    res["loader_output"] = {"og_qrels_relevant": l_og, "changed_qrels_relevant": l_ch, "n_queries": len(queries)}
    if og_rel == ch_rel:
        res["verdict"] = "UNDECIDABLE: original and changed files have equal relevant counts"
    elif (l_og, l_ch) == (og_rel, ch_rel):
        res["verdict"] = "CORRECT: loader returns the original qrels as og_qrels (no swap)"
    elif (l_og, l_ch) == (ch_rel, og_rel):
        res["verdict"] = "SWAPPED: loader's og_qrels hold the CHANGED file's data (and vice versa)"
    else:
        res["verdict"] = "INCONSISTENT: loader counts match neither assignment; inspect manually"
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--sdist")
    ap.add_argument("--cache", default=".cache/mteb127_src")
    ap.add_argument("--tasks", nargs="+", default=list(TASKS), choices=TASKS)
    ap.add_argument("--report", default="data/manifests/loader_check.json")
    a = ap.parse_args()
    logging.disable(logging.CRITICAL)
    try:
        sdist = get_sdist(a.sdist, Path(a.cache))
        _, loader_cls = load_classes(sdist)
    except ImportError as e:
        print(f"missing dependency: {e}\nrun: pip install datasets pandas pyarrow", file=sys.stderr)
        return 2
    out = {"sdist_sha256": EXPECTED_SDIST_SHA256, "tasks": {}}
    for t in a.tasks:
        folder = Path(a.raw) / "eval_mteb1.7.27" / t
        try:
            out["tasks"][t] = check_task(folder, loader_cls)
        except Exception as e:  # report, keep going
            out["tasks"][t] = {"ERROR": f"{type(e).__name__}: {e}"}
        r = out["tasks"][t]
        print(f"\n[{t}] {r.get('verdict', r.get('ERROR'))}")
        if "files" in r:
            print(f"   raw files   : original relevant={r['files']['tsv_og_relevant']}  changed relevant={r['files']['tsv_changed_relevant']}  (tsv header: {r['files']['tsv_header_og']!r})")
            print(f"   loader out  : og_qrels relevant={r['loader_output']['og_qrels_relevant']}  changed_qrels relevant={r['loader_output']['changed_qrels_relevant']}")
    Path(a.report).parent.mkdir(parents=True, exist_ok=True)
    Path(a.report).write_text(json.dumps(out, indent=1))
    print(f"\nreport written: {a.report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
