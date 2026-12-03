# StructIR: structured information-need understanding for instruction-aware retrieval

A research prototype built on FollowIR (Weller et al., NAACL 2025). It turns a search instruction into explicit MUST, MUST_NOT and
conditional rules (a typed AST with three-valued logic), judges each passage against those rules, and reranks the official FollowIR
pools with a transparent scorer. The full research specification is kept separately by the project owner. Section references such
as "README §6.3" in the code point to that specification.

## Status (2026-12-03)
| Milestone | State |
|---|---|
| M0 audit | done: `docs/reproduction_audit.md` |
| M1 adapters + evaluator | done: p-MRR checked against official MTEB code, AP/nDCG against pytrec_eval |
| M2 baselines | BM25 (B0/B2) reproduces the paper's Table 2 on all 6 numbers. Dense B1/B1b (e5-base-v2) run on the H200 (job 2896, 2026-12-03). FollowIR-7B B3 NOT run (GPU time and a stalled model download). |
| M3 annotation | the tools exist (YAML format, validator, agreement metrics), but there is a single annotator, so no agreement and no gold structure |
| M4 parser | P0 (4 templates), P0+ (cue lexicon, test-instruction exposure disclosed), P1 (Qwen2.5-7B-Instruct @a09a3545 via vLLM; run 2026-12-03: 107/208 instructions parsed, both variants of only 37/104 pairs; failures fall back to B2) |
| M5 reranking | E0 lexical evidence and the transparent scorer are run on real pools. E2 LLM judge (same Qwen model) run on all three datasets for the P1 structures (2026-12-03). Learned weights (protocol §8, fit on FollowIR-train only): P0+/E0 and P1/E2 done; P0+/E2 not run. |
| M6 ablations | A0-A4 with paired bootstrap CIs: `experiments/reports/structir_*.md` |
| M7 write-up | not started |

## Results so far (p-MRR ×100, 95% paired bootstrap CI; official pools; protocol frozen in `docs/evaluation_protocol.md`)
| | Robust04 | Core17 | News21 |
|---|---|---|---|
| B0 BM25 query only | 0.0 | 0.0 | 0.0 |
| B2 BM25 query+instruction (official) | −3.1 [−9.3, +2.8] | −1.1 [−9.9, +6.5] | −2.1 [−5.8, +1.5] |
| A4 StructIR, P0 parser + E0 | −1.5 [−3.3, −0.3] | +4.2 [−0.0, +10.8] | +0.5 [−3.7, +4.0] |
| A4 StructIR, P0+ parser + E0 | +3.4 [−2.4, +9.5] | +18.3 [+7.9, +30.7] | +15.5 [+1.7, +29.2] |
| A4 StructIR, P0+ + E0, learned weights (§8) | +2.6 [−1.0, +6.5] | +9.3 [+3.5, +16.6] | +7.6 [−0.1, +15.4] |
| A4 StructIR, P1 parser + E0 | +0.6 [−6.6, +7.9] | +6.2 [−4.6, +19.3] | +10.7 [−2.0, +23.5] |
| **A4 StructIR, P1 parser + E2 (clean test)** | +1.7 [−5.3, +8.4] | +5.3 [−6.2, +18.0] | −2.7 [−9.8, +4.0] |
| A4 StructIR, P1 + E2, learned weights (§8) | +0.5 [−6.4, +7.2] | +0.6 [−4.6, +6.1] | −4.6 [−11.4, +1.8] |
| B1b dense e5-base-v2, query+instruction | −6.8 [−12.5, −1.7] | −2.9 [−9.1, +3.5] | −2.1 [−5.3, +1.1] |

The standard metric (MAP / MAP / nDCG@5, original ranking against the original qrels) **drops** with P0+/E0: from 14.4 / 13.5 / 24.2 (A0)
to 11.4 / 12.0 / 18.9 (A4). The P0+ parser saw the test instructions (but no labels), so it is not a clean result. See
`docs/limitations.md`.

The clean test (P1 + E2, run 2026-12-03 on the H200) shows no clear p-MRR gain: every CI includes 0. Its standard metric
(corrected) is above B2 on all three datasets: 21.4 vs 16.9 / 19.6 vs 14.2 / 44.1 vs 36.1. About half the P1 parses failed, which weakens
this test. An exploratory subset analysis (pairs where both variants parsed, defined after seeing results) is in
`experiments/reports/structir_p1_e2_bothparsed_exploratory.md`. GPU commands: `scripts/gpu/README.md`.

## Quick start (CPU)
```bash
pip install -e '.[dev,baselines]' numpy && python -c "import nltk; nltk.download('stopwords')"
pytest -q
python scripts/download_datasets.py --eval --mteb 1.7.27            # into data/raw/ (gitignored, never redistribute)
python scripts/run_baselines.py                                     # B0/B2, compares with the paper (~10 min)
python scripts/run_structir.py --parser p0plus --evidence e0 --tag p0plus_e0 --dump-structure data/intermediate/structure_p0plus.jsonl
python scripts/run_structir.py --parser p0 --evidence e0 --tag p0_e0
```
GPU stages (dense, FollowIR-7B, the local-LLM parser and judge): `scripts/gpu/README.md`.

## Layout
`src/structir/` (schemas, parsing, evidence, reranking, evaluation, datasets, llm) · `scripts/` (CLIs) · `scripts/gpu/` (GPU CLIs) ·
`docs/` (audit, protocol, guidelines, limitations, research log, data dictionary) · `experiments/reports/` (result tables) ·
`experiments/runs/` (full run artifacts, local only).
