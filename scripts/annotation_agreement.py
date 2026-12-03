"""Agreement between two compiled annotation files.  python scripts/annotation_agreement.py A.compiled.jsonl B.compiled.jsonl
Use for human-vs-human (independent) or human-vs-machine-draft; the label printed says which you asked for is YOUR claim to make."""
from __future__ import annotations

import json
import sys

from structir.annotation.agreement import compare
from structir.schemas.need import need_from_dict


def load(p):
    return {r["pair_id"]: need_from_dict(r["need"]) for r in map(json.loads, filter(str.strip, open(p, encoding="utf-8")))}


if __name__ == "__main__":
    print(json.dumps(compare(load(sys.argv[1]), load(sys.argv[2])), indent=1))
