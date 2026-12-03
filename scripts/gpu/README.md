# GPU runs (your own machine: RTX 4090 and/or H200)

These steps run open-weights models locally. No paid API and no API key are needed. Every step writes files that
`scripts/run_structir.py` reads, so the final numbers come out in the same tables as the CPU runs.

The cloud session tested the glue code (the client, the file formats and the runner hand-off) against a stub server.
The models themselves were **not** run there, because it has no GPU. Do a trial run with `--limit` first.

## 0. Setup (once)
```bash
unzip structir_repo_v2.zip && cd structir
python -m venv .venv && source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e '.[dev,baselines]' numpy torch transformers sentence-transformers accelerate vllm
python -c "import nltk; nltk.download('stopwords')"
python scripts/download_datasets.py --eval --mteb 1.7.27     # ~250 MB into data/raw/ (never commit it)
pytest -q                                                    # all tests should pass
python scripts/run_structir.py --parser p0plus --evidence e0 --tag p0plus_e0 \
       --dump-structure data/intermediate/structure_p0plus.jsonl   # ~2 min CPU; reproduces the cloud numbers
```
`vllm` installs on Linux or WSL2. On native Windows, use WSL2 for steps 2 and 3.

## 1. Neural baselines (any GPU; the 4090 is enough)
```bash
# B1: dense e5-base-v2 (one of the models that built the FollowIR pools). Takes a few minutes on a 4090.
python scripts/gpu/run_neural_baselines.py --method b1 --model intfloat/e5-base-v2 --batch 128
# B3: FollowIR-7B, the paper's own model. bf16, about 16 GB. 208k passages:
#   expect roughly 1-2 h on a 4090 (--batch 8) and much less on an H200 (--batch 48).
python scripts/gpu/run_neural_baselines.py --method b3 --model jhu-clsp/FollowIR-7B \
       --revision 4d25d437e38b510c01852070c0731e8f6e1875d1 --batch 8 --tasks news21 --limit 2   # trial
python scripts/gpu/run_neural_baselines.py --method b3 --model jhu-clsp/FollowIR-7B \
       --revision 4d25d437e38b510c01852070c0731e8f6e1875d1 --batch 8
```
Sanity check for B3: the model card reports p-MRR ×100 of Robust04 13.7, News21 6.3 and Core17 16.5. Ours should land
close to those (tie-break and qrels handling differ slightly; see `docs/reproduction_audit.md`).

## 2. Local LLM server (the H200 is best for this; a 4090 can run a 7-8B model)
```bash
# H200:
vllm serve Qwen/Qwen2.5-14B-Instruct --max-model-len 8192 --enable-prefix-caching --gpu-memory-utilization 0.9
# 4090 alternative:
vllm serve Qwen/Qwen2.5-7B-Instruct --max-model-len 8192 --enable-prefix-caching --gpu-memory-utilization 0.9
```
Leave it running in its own terminal. Use the same name in `--model` below. Write the model name and the date into
`docs/research_log.md`. Pick ONE model before you look at any results, and do not switch models based on the scores.

## 3. P1 parser and E2 evidence judge
```bash
M=Qwen/Qwen2.5-14B-Instruct
# P1 parser: 208 calls (both variants of the 104 pairs). Takes minutes.
python scripts/gpu/run_parser_local.py --model $M --out data/intermediate/structure_P1.jsonl
# E2 judge: one call per pool passage per pair (104k calls). Try 2 pairs first, then the full run.
python scripts/gpu/label_evidence_local.py --model $M --structure data/intermediate/structure_P1.jsonl \
       --out data/intermediate/evidence_E2_P1.jsonl --tasks news21 --limit-pairs 2
python scripts/gpu/label_evidence_local.py --model $M --structure data/intermediate/structure_P1.jsonl \
       --out data/intermediate/evidence_E2_P1.jsonl --workers 64
```
The judge is resumable: rerunning a command reuses the cache in `data/intermediate/llm_cache.db`. A rough estimate for
a 14B model on an H200 is 1-3 h for the full judge run. If time is short, run `--tasks news21 core17` first, because
those are the smallest datasets.

Optional second judge run on the P0+ structures, which separates the parser effect from the evidence effect:
```bash
python scripts/gpu/label_evidence_local.py --model $M --structure data/intermediate/structure_p0plus.jsonl \
       --out data/intermediate/evidence_E2_p0plus.jsonl --workers 64
```

## 4. StructIR with the GPU outputs (CPU, about 2 min each)
```bash
python scripts/run_structir.py --parser file --structure data/intermediate/structure_P1.jsonl \
       --evidence file --evidence-file data/intermediate/evidence_E2_P1.jsonl --tag p1_e2
python scripts/run_structir.py --parser p0plus --evidence file \
       --evidence-file data/intermediate/evidence_E2_p0plus.jsonl --tag p0plus_e2        # optional
python scripts/run_structir.py --parser file --structure data/intermediate/structure_P1.jsonl --evidence e0 --tag p1_e0
```
Each run writes `experiments/reports/structir_<tag>.md`. Copy those tables into the write-up. The main comparison
is p1_e2 against B2 and B3. That is the first StructIR result with no test-set exposure in the parser.
