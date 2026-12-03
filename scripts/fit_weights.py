"""Learn the transparent scorer's weights (alpha, beta, gamma, delta) on FollowIR-TRAIN, never on the test pairs.

The PDF proposal: "A stronger implementation can learn alpha, beta, gamma, delta rather than treating manually chosen weights
as the final model". The protocol (§6) forbids tuning on the 104 test pairs, so the weights are fit on jhu-clsp/FollowIR-train
(1,776 (query, instruction, document, true/false) examples; apache-2.0; disjoint from the test narratives by construction).

Features per (instruction, document), computed exactly as the test-time scorer does (reranking/transparent.py):
  topical      official BM25 of the query over ALL train documents, divided by the max over that pool
  must, must_not, conditional   component_scores() of the parsed structure with the evidence labels (UNKNOWN = 0)
Model: L2 logistic regression (C=1.0, no tuning) on label true/false. The ranking only depends on the coefficient ratios, so
the weights are rescaled to alpha = 1. Coefficients that come out negative are reported as they are, not clipped.
Instances whose structure failed to parse (P1) are dropped and counted. A 5-fold grouped CV AUC is reported as a sanity check.

  python scripts/fit_weights.py --parser p0plus --evidence e0 --out experiments/reports/weights_p0plus_e0.json
  python scripts/fit_weights.py --parser file --structure data/intermediate/structure_train_P1.jsonl \
         --evidence file --evidence-file data/intermediate/evidence_train_E2_P1.jsonl --out experiments/reports/weights_p1_e2.json
Then: run_structir.py ... --weights-file experiments/reports/weights_<tag>.json --tag <tag>_learned
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

TRAIN = "data/raw/train/followir_train/train.jsonl"


def load_train(path: str) -> list[dict]:
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    for i, r in enumerate(rows):
        r["doc_id"] = f"t{i}"
        r["pair_id"] = f"train/{r['id']}"
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--train", default=TRAIN)
    ap.add_argument("--parser", choices=["p0", "p0plus", "file"], default="p0plus")
    ap.add_argument("--structure")
    ap.add_argument("--evidence", choices=["e0", "file"], default="e0")
    ap.add_argument("--evidence-file")
    ap.add_argument("--out", required=True)
    ap.add_argument("--dump-structure", help="write the train structures used (JSONL) for the GPU judge")
    a = ap.parse_args()

    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import GroupKFold

    from structir.annotation.yaml_format import normalize_ws
    from structir.evidence.lexical import LexicalJudge
    from structir.parsing.cue_parser import parse_cues
    from structir.parsing.rule_based import parse_rule_based
    from structir.reranking.transparent import component_scores
    from structir.retrieval.official_bm25 import OfficialBM25
    from structir.schemas.ast import Tri
    from structir.schemas.need import need_from_dict, need_to_dict
    from structir.schemas.validation import SchemaError, validate_need

    rows = load_train(a.train)
    bm = OfficialBM25()
    from rank_bm25 import BM25Okapi
    idx = BM25Okapi([[t for t in bm.clean(r["document"]).split(" ") if t] for r in rows])
    structs = {}
    if a.parser == "file":
        for l in open(a.structure, encoding="utf-8"):
            if l.strip():
                rec = json.loads(l)
                structs[rec["pair_id"]] = rec["need"]
    ev_ext: dict = {}
    if a.evidence == "file":
        for l in open(a.evidence_file, encoding="utf-8"):
            if l.strip():
                rec = json.loads(l)
                ev_ext[(rec["pair_id"], rec["doc_id"])] = rec["labels"]
    judge = LexicalJudge() if a.evidence == "e0" else None
    dump = open(a.dump_structure, "w", encoding="utf-8") if a.dump_structure else None

    X, y, groups, dropped, dumped = [], [], [], 0, set()
    qcache: dict = {}
    for r in rows:
        ins = r["instruction"]
        try:
            if a.parser == "p0":
                need = parse_rule_based(ins, r["query"]); validate_need(need, ins)
            elif a.parser == "p0plus":
                need = parse_cues(ins, r["query"]); validate_need(need, ins)
            else:
                if r["pair_id"] not in structs:
                    raise SchemaError("no structure")
                need = need_from_dict(structs[r["pair_id"]]); validate_need(need, normalize_ws(ins))
        except SchemaError:
            dropped += 1
            continue
        if dump and r["pair_id"] not in dumped:
            dumped.add(r["pair_id"])
            dump.write(json.dumps({"pair_id": r["pair_id"], "variant": "changed", "need": need_to_dict(need)}, ensure_ascii=False) + "\n")
        if r["query"] not in qcache:
            s = idx.get_scores([t for t in bm.clean(r["query"]).split(" ") if t])
            qcache[r["query"]] = s / s.max() if s.max() > 0 else s * 0
        topical = float(qcache[r["query"]][int(r["doc_id"][1:])])
        qmap = {x.id: (x.evidence_quote or x.text) for x in need.atoms()}
        if a.evidence == "e0":
            ps = judge.stems(r["document"])
            assign = {aid: judge.label(judge.atom_stems(q), ps) for aid, q in qmap.items()}
        else:
            lab = ev_ext.get((r["pair_id"], r["doc_id"]), {})
            assign = {aid: Tri(str(lab[q]).lower()) if q in lab else Tri.UNKNOWN for aid, q in qmap.items()}
        c = component_scores(need, assign, 0.0)
        X.append([topical, c["must"], c["must_not"], c["conditional"]])
        y.append(1 if r["label"] == "true" else 0)
        groups.append(r["query"])
    if dump:
        dump.close()
    X, y = np.array(X), np.array(y)
    clf = LogisticRegression(C=1.0, max_iter=1000).fit(X, y)
    coef = clf.coef_[0]
    aucs = []
    for tr, te in GroupKFold(n_splits=5).split(X, y, groups):
        m = LogisticRegression(C=1.0, max_iter=1000).fit(X[tr], y[tr])
        aucs.append(roc_auc_score(y[te], m.decision_function(X[te])))
    a0_auc = roc_auc_score(y, X[:, 0])
    alpha = coef[0] if coef[0] > 0 else 1.0
    w = {"alpha": 1.0, "beta": float(coef[1] / alpha), "gamma": float(coef[2] / alpha), "delta": float(coef[3] / alpha)}
    nz = {k: int((X[:, i] != 0).sum()) for i, k in enumerate(["topical", "must", "must_not", "conditional"])}
    out = {"weights": w, "raw_coef": coef.tolist(), "intercept": float(clf.intercept_[0]), "n_used": int(len(y)), "n_dropped_unparsed": dropped,
           "n_nonzero_feature": nz, "cv_auc_grouped_5fold": [float(x) for x in aucs], "cv_auc_mean": float(np.mean(aucs)),
           "topical_only_auc": float(a0_auc), "parser": a.parser, "evidence": a.evidence if a.evidence == "e0" else a.evidence_file,
           "train_file": a.train, "note": "Fit on FollowIR-train only; alpha rescaled to 1; ranking depends only on ratios."}
    if coef[0] <= 0:
        out["warning"] = "topical coefficient <= 0; weights NOT rescaled by it"
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
