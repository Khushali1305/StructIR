"""Neural baselines on the official FollowIR pools (GPU): B1 dense and B3 FollowIR-7B. Same evaluation and run artifacts
as scripts/run_structir.py, so the numbers are directly comparable.

  pip install torch transformers sentence-transformers accelerate
  # B1: dense bi-encoder (e5-base-v2 is one of the five models used to build the FollowIR pools)
  python scripts/gpu/run_neural_baselines.py --method b1 --model intfloat/e5-base-v2 --batch 128
  # B3: FollowIR-7B (bf16 needs ~16 GB; fits an RTX 4090 at --batch 4-8, an H200 at --batch 32+)
  python scripts/gpu/run_neural_baselines.py --method b3 --model jhu-clsp/FollowIR-7B --revision 4d25d437e38b510c01852070c0731e8f6e1875d1 --batch 8

B1 writes two runs: B1_dense_query (query only; p-MRR 0 by construction) and B1b_dense_query_plus_instruction.
B3 writes B3_followir7b (query + " " + instruction inside the model-card template; score = P(true) from the true/false logits).
The template and scoring are copied from the FollowIR-7B model card (revision above). The model card reports p-MRR x100
Robust04 13.72, News21 6.26, Core17 16.48 (MTEB 1.7.27); our tie-break and qrels handling are documented in the audit.
Scores are cached per pair under data/intermediate/neural_cache/, so an interrupted run resumes.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FOLLOWIR_TEMPLATE = ("<s> [INST] You are an expert Google searcher, whose job is to determine if the following document is relevant to the "
                     "query (true/false). Answer using only one word, one of those two choices.\n\nQuery: {query}\nDocument: {text}\n"
                     "Relevant (only output one word, either \"true\" or \"false\"): [/INST] ")
PRIMARY = {"robust04": "map_og", "core17": "map_og", "news21": "ndcg5_og"}


class Dense:
    def __init__(self, model: str, revision: str | None, batch: int, max_len: int, device: str = "cuda"):
        from sentence_transformers import SentenceTransformer
        self.m = SentenceTransformer(model, revision=revision, device=device)
        self.m.max_seq_length = max_len
        self.batch = batch
        self.e5 = "e5" in model.lower()
        self._doc_cache: dict[str, object] = {}

    def encode_docs(self, ids, texts):
        todo = [(i, t) for i, t in zip(ids, texts) if i not in self._doc_cache]
        if todo:
            emb = self.m.encode([("passage: " if self.e5 else "") + t for _, t in todo], batch_size=self.batch,
                                normalize_embeddings=True, convert_to_tensor=True, show_progress_bar=False)
            for (i, _), e in zip(todo, emb):
                self._doc_cache[i] = e
        import torch
        return torch.stack([self._doc_cache[i] for i in ids])

    def score(self, query: str, ids, texts) -> list[float]:
        D = self.encode_docs(ids, texts)
        q = self.m.encode([("query: " if self.e5 else "") + query], normalize_embeddings=True, convert_to_tensor=True)
        return (D @ q[0]).float().cpu().tolist()


class FollowIR7B:
    def __init__(self, model: str, revision: str | None, batch: int, max_len: int):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.torch = torch
        self.tok = AutoTokenizer.from_pretrained(model, revision=revision, padding_side="left")
        self.tok.pad_token = self.tok.eos_token
        self.model = AutoModelForCausalLM.from_pretrained(model, revision=revision, torch_dtype=torch.bfloat16, device_map="cuda").eval()
        v = self.tok.get_vocab()
        self.t_false, self.t_true = v["false"], v["true"]
        self.batch, self.max_len = batch, max_len

    def score(self, query: str, ids, texts) -> list[float]:
        torch = self.torch
        out: list[float] = []
        prompts = [FOLLOWIR_TEMPLATE.format(query=query, text=t) for t in texts]
        for s in range(0, len(prompts), self.batch):
            enc = self.tok(prompts[s:s + self.batch], padding=True, truncation=True, max_length=self.max_len,
                           return_tensors="pt").to("cuda")  # special tokens as in the model card
            with torch.no_grad():
                logits = self.model(**enc).logits[:, -1, :]
            two = torch.stack([logits[:, self.t_false], logits[:, self.t_true]], dim=1).float()
            out += torch.nn.functional.log_softmax(two, dim=1)[:, 1].exp().cpu().tolist()
        return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--method", choices=["b1", "b3"], required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--revision")
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--tasks", nargs="+", default=["robust04", "core17", "news21"])
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--max-len", type=int, default=None, help="token limit (default 512 for b1, 2048 for b3)")
    ap.add_argument("--limit", type=int, help="first N pairs per task (trial; metrics then cover only those pairs)")
    ap.add_argument("--out", default="experiments/runs")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--device", default="cuda", help="b1 only: cuda or cpu")
    a = ap.parse_args()

    from structir.datasets.followir import load_followir_v1
    from structir.datasets.pairs import PairedDataset
    from structir.pipeline import evaluate, write_run
    from structir.utils.hashing import sha256_json
    from structir.utils.seed import set_seed

    set_seed(a.seed)
    max_len = a.max_len or (512 if a.method == "b1" else 2048)
    scorer = Dense(a.model, a.revision, a.batch, max_len, a.device) if a.method == "b1" else FollowIR7B(a.model, a.revision, a.batch, max_len)
    cache_dir = REPO / "data" / "intermediate" / "neural_cache" / (a.model.replace("/", "__") + "_" + str(max_len))
    cache_dir.mkdir(parents=True, exist_ok=True)
    for task in a.tasks:
        ds = load_followir_v1(Path(a.raw) / "eval_mteb1.7.27" / task, task)
        if a.limit:
            ds = PairedDataset(ds.name, ds.corpus, ds.topics[: a.limit], ds.provenance)
        variants = {"b1": [("B1_dense_query", False), ("B1b_dense_query_plus_instruction", True)],
                    "b3": [("B3_followir7b", True)]}[a.method]
        runs = {m: {} for m, _ in variants}
        t0 = time.time()
        for i, t in enumerate(ds.topics, 1):
            cf = cache_dir / f"{task}_{t.pair_id}.json"
            cached = json.loads(cf.read_text()) if cf.exists() else {}
            ids = list(t.pool)
            texts = [ds.corpus[d] for d in ids]
            for m, with_ins in variants:
                for v in ("og", "changed"):
                    key = f"{m}|{v}" if with_ins else f"{m}|q"
                    if key not in cached:
                        q = t.query if not with_ins else (t.query + " " + t.instruction(v))
                        cached[key] = scorer.score(q, ids, texts)
                    runs[m][t.run_id(v)] = dict(zip(ids, cached[key]))
            cf.write_text(json.dumps(cached))
            print(f"  [{task}] {i}/{len(ds.topics)} pairs, {time.time() - t0:.0f}s", flush=True)
        for m, _ in variants:
            met = evaluate(ds, runs[m], "doc_id_desc")
            met["p_mrr_insertion_tiebreak"] = evaluate(ds, runs[m], "insertion")["p_mrr"]
            met["primary_metric"] = PRIMARY[task]
            suffix = f"_limit{a.limit}" if a.limit else ""
            write_run(Path(a.out) / f"baseline_{task}_{m}_seed{a.seed}{suffix}", ds, m,
                      {"task": task, "method": m, "model": a.model, "revision": a.revision, "max_len": max_len, "seed": a.seed},
                      runs[m], {}, met, a.seed, REPO, warning="NEURAL BASELINE on the official pool (GPU run).",
                      extra_manifest={"dataset_hash": sha256_json(json.loads(ds.provenance["file_sha256"])), "model": a.model,
                                      "model_revision_requested": a.revision, "qrels_source": "v1 jsonl"})
            print(f"[{task}] {m}: p-MRR {met['p_mrr']*100:+.2f}  {PRIMARY[task]} {met[PRIMARY[task]]*100:.2f}  "
                  f"paper-protocol {met[PRIMARY[task].replace('_og', '_og_on_changed_qrels')]*100:.2f}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
