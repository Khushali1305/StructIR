"""Download FollowIR evaluation and training datasets from Hugging Face into data/raw/ (gitignored).

NOT TESTED AGAINST THE LIVE HUB: the development sandbox could not resolve huggingface.co. Only --dry-run
and syntax were exercised there. Run on a machine with internet access.

Evaluation sets use the revisions pinned in the MTEB source code (audited in docs/reproduction_audit.md):
  --mteb 1.7.27 : jhu-clsp/{robust04,core17,news21}-instructions
  --mteb 2.26.23: mteb/{Robust04,Core17,News21}InstructionRetrieval
Training set (FollowIR-train) has no pinned revision in the sources I audited, so the current HEAD commit is
resolved at download time and recorded in the manifest. Pin it afterwards.

Examples
  python scripts/download_datasets.py --dry-run
  python scripts/download_datasets.py --eval --mteb 1.7.27
  python scripts/download_datasets.py --eval --mteb 2.26.23 --train
  python scripts/download_datasets.py --all
  python scripts/download_datasets.py --train --try-train-raw   # optional; that repo id is unverified
Optional: export HF_TOKEN=... (needed only for gated/rate-limited access).
Licensing: check each dataset card before use; never commit downloaded data (data/raw/ is gitignored).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

EVAL = {
    "1.7.27": {
        "robust04": ("jhu-clsp/robust04-instructions", "a5a1c4fe2bc528ac12e83f8cdf82178da85d2f1d"),
        "core17": ("jhu-clsp/core17-instructions", "e39ff896cf3efbbdeeb950e6bd7c79f266995b07"),
        "news21": ("jhu-clsp/news21-instructions", "e0144086b45fe31ac125e9ac1a83b6a409bb6ca6"),
    },
    "2.26.23": {
        "robust04": ("mteb/Robust04InstructionRetrieval", "0495a5cb69aa8fa5bca81bd56ac248911c19eeb6"),
        "core17": ("mteb/Core17InstructionRetrieval", "67d8733dd0691f08f34ed9dda5941578cba8d91c"),
        "news21": ("mteb/News21InstructionRetrieval", "c6fffeb9cdd95c1ffa81c62c687b48b56352872b"),
    },
}
TRAIN = {
    # Card verified (apache-2.0, ~1800 filtered query/instruction pairs; single file train.jsonl).
    "followir_train": ("jhu-clsp/FollowIR-train", None),
}
# NOT VERIFIED TO EXIST: this id returned "Repository Not Found" (401) for a real user run, and a web search found
# no such repo. Kept only behind --try-train-raw so it can never fail a normal run.
UNVERIFIED = {
    "followir_train_raw": ("jhu-clsp/FollowIR-train-raw", None),
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def plan(args) -> list[tuple[str, str, str, str | None, Path]]:
    items = []
    if args.eval or args.all:
        versions = ["1.7.27", "2.26.23"] if args.mteb == "both" else [args.mteb]
        for v in versions:
            for name, (repo, rev) in EVAL[v].items():
                items.append(("eval", f"mteb{v}/{name}", repo, rev, Path(args.out) / f"eval_mteb{v}" / name))
    if args.train or args.all:
        for name, (repo, rev) in TRAIN.items():
            items.append(("train", name, repo, rev, Path(args.out) / "train" / name))
        if args.try_train_raw:
            for name, (repo, rev) in UNVERIFIED.items():
                items.append(("train?", name, repo, rev, Path(args.out) / "train" / name))
    return items


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--eval", action="store_true", help="download Robust04/Core17/News21 evaluation sets")
    ap.add_argument("--train", action="store_true", help="download FollowIR-train")
    ap.add_argument("--all", action="store_true", help="eval (both MTEB layouts) + FollowIR-train")
    ap.add_argument("--try-train-raw", action="store_true", help="also try jhu-clsp/FollowIR-train-raw (id UNVERIFIED)")
    ap.add_argument("--mteb", choices=["1.7.27", "2.26.23", "both"], default="both")
    ap.add_argument("--out", default="data/raw")
    ap.add_argument("--manifest-dir", default="data/manifests")
    ap.add_argument("--dry-run", action="store_true", help="print the plan, download nothing")
    args = ap.parse_args()
    if not (args.eval or args.train or args.all):
        args.eval = True  # sensible default

    items = plan(args)
    print(f"{'role':6s} {'repo':46s} {'revision':42s} target")
    for role, _, repo, rev, target in items:
        print(f"{role:6s} {repo:46s} {(rev or 'HEAD (resolved+recorded)'):42s} {target}")
    if args.dry_run:
        return 0

    try:
        from huggingface_hub import HfApi, snapshot_download
    except ImportError:
        print("pip install huggingface_hub", file=sys.stderr)
        return 2

    token = os.environ.get("HF_TOKEN")
    api = HfApi(token=token)
    manifest = {"timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "datasets": [], "failures": []}
    failures = []
    for role, key, repo, rev, target in items:
        try:
            resolved = rev or api.dataset_info(repo).sha
            target.mkdir(parents=True, exist_ok=True)
            local = Path(snapshot_download(repo_id=repo, repo_type="dataset", revision=resolved,
                                           local_dir=str(target), token=token))
            files = sorted(p for p in local.rglob("*") if p.is_file() and ".cache" not in p.parts)
            manifest["datasets"].append({
                "role": role, "key": key, "repo": repo, "requested_revision": rev, "resolved_revision": resolved,
                "n_files": len(files), "total_bytes": sum(p.stat().st_size for p in files),
                "files": {str(p.relative_to(local)): sha256_file(p) for p in files},
            })
            print(f"OK   {repo} @ {resolved[:12]}  ({len(files)} files)")
        except Exception as e:  # keep going; report all failures at the end
            failures.append((repo, repr(e)))
            manifest["failures"].append({"repo": repo, "error": str(e).splitlines()[0]})
            print(f"FAIL {repo}: {e}", file=sys.stderr)

    mdir = Path(args.manifest_dir)
    mdir.mkdir(parents=True, exist_ok=True)
    out = mdir / f"download_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}.json"
    out.write_text(json.dumps(manifest, indent=1))
    print(f"manifest: {out}")
    print(f"\nSUMMARY: {len(manifest['datasets'])} succeeded, {len(failures)} failed")
    for d in manifest["datasets"]:
        print(f"  OK   {d['repo']:46s} {d['n_files']:3d} files {d['total_bytes']/1e6:8.1f} MB")
    for repo, err in failures:
        print(f"  FAIL {repo}", file=sys.stderr)
    if failures:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
