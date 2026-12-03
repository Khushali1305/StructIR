# Research log
## 2026-10-27 — M0 (audit + scaffold + synthetic smoke)
- Read StructIR README fully; audited FollowIR paper (arXiv v3), official repo @61ad33e, MTEB 1.7.27 and 2.26.23 source. See `docs/reproduction_audit.md`.
- Found/confirmed: fixed-pool rerank protocol; p-MRR tie-break differs across MTEB versions; conflicting `mteb` pins in official requirements; possible og/changed qrel cross-assignment in 1.7.27 loader (unverified behaviour).
- Implemented: typed AST + Kleene 3-valued logic, InformationNeed schema/validation, P0 rule parser, pair-preserving dataset model, independent p-MRR/AP/nDCG (cross-checked vs official MTEB code and pytrec_eval), BM25, transparent scorer, run-artifact writer, synthetic collection (hand-written by the implementer).
- Synthetic smoke run executed (plumbing only; oracle structure/evidence for A* methods). No FollowIR data touched. No claims about retrieval quality.
- Blockers: no HF access, no GPU, 3 GB RAM in this sandbox.

## 2026-10-27 — Data downloaded and inspected
- Evaluation data (both MTEB layouts) and FollowIR-train downloaded by `scripts/download_datasets.py`; `FollowIR-train-raw` repo id was wrong/nonexistent (removed from defaults).
- `scripts/inspect_followir.py` run on real data: counts 52/20/32 confirmed; all edits narrow relevance; v1 and v2 agree; pool = 1000/query covering all judged docs. Details in audit §11.
- 1.7.27 loader og/changed cross-assignment: premise (data labels) confirmed correct; runtime behaviour still to be executed.

## 2026-10-27 — Loader check on real data
- `check_mteb_loader.py` on real files: MTEB 1.7.27 loader swaps og/changed qrels for all three tasks (exact counts in audit §7).
- New finding: News21 v1 qrels_changed .tsv (666 relevant) != .jsonl (523). Wrote `scripts/compare_qrels_sources.py`; result pending. Robust04/Core17 unaffected.

## 2026-11-08 — qrels sources compared; baselines prepared
- News21 v1 .tsv changed qrels = incomplete edit of .jsonl (143 rows, 26 queries, all grade->0). StructIR uses .jsonl/v2. Robust04/Core17 fully consistent.
- Licenses read from cards: v2 = mit, v1 = none declared (audit 8b).
- Replicated official BM25 (per-query pool IDF, Porter stem, query+instruction) and tested vs extracted official code. Added real-data loader (v1 jsonl) and scripts/run_baselines.py. NOT yet run on real data.

## 2026-11-17 — BM25 baseline reproduced
- Real-data run of official-style BM25 (B2) matches paper Table 2 BM25 row: p-MRR on all 3 datasets, standard scores when scored as original ranking vs CHANGED qrels (12.07/8.07/19.30 vs 12.1/8.1/19.3). Explains the 22.4 vs 13.2 gap; consistent with the MTEB 1.7.27 loader swap.
- pipeline.evaluate and run_baselines now report both 'paper-protocol' and 'corrected' standard scores. Baseline milestone (M2, BM25 part) done; neural baselines still need a GPU decision.

## 2026-11-17 — M1 and M2 (BM25 part) acceptance met
- Full real-data run with the corrected pipeline: B2 official-style BM25 matches paper Table 2 BM25 on all 6 checks (3 standard scores in paper-protocol form, 3 p-MRR), see docs/evidence/baseline_run_v2_2026-11-17.txt.
- README acceptance: M1 (adapters, synthetic collection, evaluator verified vs official code, auditable baseline metrics) met; M2 "at least one official benchmark baseline reproducible" met. Not done in M2: dense/full-instruction baseline and a FollowIR-compatible neural reranker (need GPU/hardware decision).
- Next: M3 annotation pilot (20 pairs, two independent annotators) -- blocked on a second human annotator; M4/M5 need an LLM/NLI access decision.

## 2026-11-17 — 3-day plan; annotation pilot kit (M3-lite)
- User has 3 days. Scoped plan agreed in chat: finish a reduced study (12-pair pilot, deterministic + prompted parser on gold, diagnostics), report honestly what is not done.
- Real data facts for the pilot: only 54/104 edits are pure appends (robust04 16/52, core17 10/20, news21 28/32); edit text is short (median 8-11 words). Edits are mostly exclusions.
- Built: YAML annotation format + compiler/validator (quotes -> spans, in_edit flags), agreement metrics, pilot sampler (seed 0). Design decision: OR over exclusions / AND over requirements rejected (logically redundant; would create spurious disagreement).
- Format trial on 4 real pairs by the assistant (not shipped, to avoid anchoring the human annotator).

## 2026-12-02 — Model-backed components built (parser P1, document judge, cache, runners)
- Added: LLM client (stdlib, retries; UNTESTED vs live API), sqlite response cache, concurrent batch runner, per-passage evidence judge (one call per passage for all atoms; unparseable -> UNKNOWN), prompted parser P1 (output = same dict as human YAML, validated by compile_annotation, one repair round, failure -> need=None for baseline fallback), CLIs with --dry-run (run_parser.py, label_evidence.py).
- Bug found by test and fixed: `if cache:` was False for an empty SqliteCache (defines __len__) so nothing was ever cached; now `is not None`. Regression test added.
- Parser few-shot examples are synthetic and each is tested to compile against its own instruction.
- Not done: run_structir (ablation runner over real pools), bootstrap CIs, dense/FollowIR-7B scripts. Blocked on user answers: annotators, model access, GPU.

## 2026-12-02 (evening) — First real StructIR runs (A0-A4) on the official pools
- Deadline context: the user has ~18 h. There is no second annotator, so M3 is single-annotator at most and agreement cannot be reported. Logged as a limitation.
- The user has an RTX 4090 and H200 access. The LLM stages (P1 parser, E2 judge) were switched from a paid API to a local open-weights model served by vLLM (`llm/client.py: OpenAICompatClient`, `scripts/gpu/`).
- Cloud session: Hugging Face was reachable after allow-listing; the v1 eval data was downloaded (manifest in data/manifests/). B0/B2 were re-run and matched the paper on all 6 numbers again (`experiments/reports/log_*`).
- `docs/evaluation_protocol.md` written and frozen BEFORE the first A* run: primary = p-MRR per dataset; principal comparisons C1-C3; paired bootstrap over pairs (10k, seed 0); weights fixed at 1, UNKNOWN = 0.
- Built: P0+ cue parser (`parsing/cue_parser.py`; DISCLOSED test-instruction exposure, no qrels), E0 lexical evidence (`evidence/lexical.py`, never emits FALSE), `scripts/run_structir.py` (A0-A4 + B0/B2, bootstrap, run artifacts, structure dump/import, evidence import).
- Bug found and fixed: the P1 parser rejected a valid "no conditions" output (an annotation-file rule applied to machine parses), so such instructions would always have fallen back to B2. Regression test added.
- Results (x100, 95% CI), A4 with P0+/E0: p-MRR Robust04 +3.4 [-2.4, +9.5], Core17 +18.3 [+7.9, +30.7], News21 +15.5 [+1.7, +29.2]; B2 -3.1 / -1.1 / -2.1. The gain comes from MUST_NOT (A2); MUST (A1) is ~0. Standard metric drops (Robust04 MAP 14.4 -> 11.4, Core17 13.5 -> 12.0, News21 nDCG@5 24.2 -> 18.9; B2 is 16.9 / 14.2 / 36.1): lexical exclusion evidence penalises relevant documents that only mention an excluded term.
- With the original P0 (written before seeing the data): structure differs og/changed in only 21/104 pairs; A4 p-MRR -1.5 / +4.2 / +0.5. So the P0+ gains depend on a parser that saw the test instructions; the clean test is P1 (LLM, synthetic few-shot) on the GPU.
- Not done here (no GPU): B1 dense, B3 FollowIR-7B, P1, E2. Scripts and commands are in `scripts/gpu/README.md`; glue tested against a stub server only.

## 2026-12-03 — GPU runs: P1 parser + E2 judge (Qwen2.5-7B-Instruct), B1 dense; B3 not run
- Hardware: the college SLURM cluster, NOT the planned 4090 + H200 machine. There is no RTX 4090. Everything GPU ran in one job (2896, 1 h 06 min) on gpunode2's **H200 NVL**, so Track A and Track B shared one GPU. vLLM ran with `--gpu-memory-utilization 0.6` (plan: 0.9) to leave room for B1; this changes memory only, not outputs. Env: Python 3.12 conda env on node-local disk, torch 2.14.0+cu130, vLLM 0.34.0. CPU parts (setup, StructIR runs) on the login node, Python 3.13.
- Setup: data downloaded with `--mteb 1.7.27` (manifest in data/manifests/). `pytest -q` gave 1 failure (`ModuleNotFoundError: tests`, an import-path issue: tests/ has no `__init__.py`); `python -m pytest -q` passes everything (3 skipped). P0+/E0 reproduced exactly: A4 p-MRR +3.36 / +18.26 / +15.49.
- Models (HF snapshots): Qwen/Qwen2.5-7B-Instruct @ a09a35458c702b33eeacc393d103063234e8bc28 (picked in the plan before any result; 7B, not the 14B in scripts/gpu/README.md); intfloat/e5-base-v2 @ f52bf8ec8c7124536f0efb74aca902b2995e5bcd.
- P1 parser (prompt parser_v1:213e78e6, unchanged): 208 instances, 107 parsed, **101 failed** (repaired 33). Per dataset: news21 39/64 variants parsed, core17 20/40, robust04 48/104. Main causes: atom quotes not verbatim in the instruction; rule-schema violations (AND with MUST, wrong roles under ONLY_IF/EXCEPTION). Failed variants fall back to B2, so "Fallbacks to B2" is 56 / 20 / 25 variants (Robust04 / Core17 / News21). Details: data/intermediate/structure_P1.report.json.
- E2 judge (same model, temperature 0, --workers 64): trial 2 news21 pairs 106 s (~53 s/pair while sharing the GPU with B1). Full news21+core17 run (39 pairs with structure) 23 min 24 s; robust04 (31 pairs) 18 min 58 s; ~35-43 s/pair, prefill-bound. Labels: news21+core17 true 6614 / false 114253 / unknown 56133; robust04 true 4819 / false 63530 / unknown 27651. 0 request errors, 0 unparsed, 2013 missing atom labels (scored UNKNOWN).
- Results p1_e2 (experiments/reports/structir_p1_e2.md), A4 p-MRR x100 [95% CI]: Robust04 +1.73 [-5.28, +8.44], Core17 +5.34 [-6.19, +18.04], News21 -2.70 [-9.84, +4.00]; none is clear. Standard metric (corrected) A4 vs B2: 21.36 vs 16.86 / 19.60 vs 14.21 / 44.12 vs 36.06. p1_e0 A4 p-MRR: +0.57 / +6.20 / +10.71. With ~25-55% of variants falling back to B2, A0 is no longer 0 (one variant topic-only, the other B2), so these p-MRR values mix the parser's failures with the method.
- B1 dense e5-base-v2 (scripts/baseline_ci.py added for CIs, same bootstrap: 10k, seed 0): B1b (query+instruction) p-MRR Robust04 -6.81 [-12.48, -1.68], Core17 -2.92 [-9.08, +3.52], News21 -2.08 [-5.30, +1.07]. ~4 min per run.
- **B3 FollowIR-7B NOT run.** It was stopped before it started scoring: 104k passages on a shared GPU could not finish before the deadline, and the model download from gpunode2 later stalled at ~3 MB/s (about 70 min left). No B3 numbers exist.
- Housekeeping: run folders from a first p1_e2/p1_e0 run on news21+core17 (identical numbers) moved to experiments/runs/_superseded_20261203/ because write_run refuses to overwrite. A news21-only safety run is under tag p1_e2_news21_safety (same numbers as p1_e2 news21). Job scripts and logs are in logs/.
## 2026-12-03 (evening) — Learned weights on FollowIR-train (append this to docs/research_log.md)
- The proposal PDF asks for learned alpha..delta. Protocol amendment §8 written BEFORE any learned-weight test run: fit on FollowIR-train only (1,776 examples, apache-2.0), L2 logistic regression C=1, alpha rescaled to 1, same parser and evidence on train and test.
- New: scripts/fit_weights.py, scripts/gpu/prepare_train_local.py (P1 parse + E2 judge of train with the local LLM), run_structir.py --weights-file. pytest config fixed (pythonpath = ["."]) so plain `pytest -q` works.
- CPU result, P0+/E0: learned weights alpha=1, beta=0.20, gamma=0.18, delta=0.07 (train grouped 5-fold CV AUC 0.768 vs topical-only 0.744). Test A4 p-MRR x100: Robust04 +2.6 [-1.0, +6.5], Core17 +9.3 [+3.5, +16.6], News21 +7.6 [-0.1, +15.4]; standard metric 13.4 / 12.8 / 23.6 (fixed weights: 11.4 / 12.0 / 18.9; B2: 16.9 / 14.2 / 36.1). Learned weights trade some instruction sensitivity for much less damage to the standard metric.

## 2026-12-03 (night) — Patch v4 applied; P1/E2 learned weights; exploratory both-parsed subset
- Patch v4 applied after a backup (structir_backup_v3/, without .venv to save quota). The run_structir.py diff contained only the patch's additions (--weights-file and weights source), so no hand merge was needed. Plain `pytest -q` passes (3 skipped). FollowIR-train downloaded (jhu-clsp/FollowIR-train @ 545192353a01, 1,776 rows; manifest data/manifests/download_20261203T163641Z.json). scikit-learn 1.9.1 added to the login venv (fit_weights.py needs it; not declared in pyproject).
- P0+/E0 learned-weights check (tag p0plus_e0_learned_check) reproduces A4 p-MRR +2.61 / +9.28 / +7.62 exactly.
- GPU (H200 NVL, gpunode2; vLLM Qwen2.5-7B-Instruct @a09a3545, same flags as job 2896, llm_cache.db reused). Job 2964 FAILED in step 2a after 38 s: for one train instruction compile_annotation raised TypeError (a string `nth`), and the single exception aborted the whole ThreadPoolExecutor map. Fix in scripts/gpu/prepare_train_local.py only: an exception for one item counts as a failed parse for that item (original kept in logs/prepare_train_local.py.orig_patch_v4). The parser, prompts and compile_annotation are unchanged. Job 2965: 1 min 13 s total; 2a 13.6 s, 2b 22.7 s.
- Train P1 parse: 777/1,277 instructions (60.8%); 2 of the failures were the exception (03.novelty.topics.txt---N5, TREC2015-MB-testtopics.txt---MB345). Train E2 judge: 1,033 documents, labels true 1,211 / false 1,315 / unknown 629.
- weights_p1_e2.json: alpha 1, beta 1.969, gamma -0.017, delta -0.016; n_used 1,048 (728 dropped: unparsed); grouped 5-fold CV AUC 0.962 vs topical-only 0.736. The MUST_NOT weight is about 0. The high AUC is likely helped by FollowIR-train's synthetic documents, which were written to satisfy or violate the instruction (not checked).
- p1_e2_learned: run with BOTH test evidence files (evidence_E2_P1.jsonl + evidence_E2_P1_robust04.jsonl), as p1_e2 did. The command as written passed only the first, which would have left Robust04 without E2 labels. A4 p-MRR x100: Robust04 +0.50 [-6.39, +7.19], Core17 +0.59 [-4.62, +6.14], News21 -4.57 [-11.40, +1.78]. Standard metric (corrected) A4: 21.34 / 19.89 / 44.31 (B2 16.86 / 14.21 / 36.06).
- EXPLORATORY, defined after seeing results: p1_e2 on pairs where both og and changed parsed (scripts/analysis_both_parsed.py; experiments/reports/structir_p1_e2_bothparsed_exploratory.md). n = 17/52, 7/20, 13/32. A4 p-MRR +9.04 [-2.84, +21.48], +16.65 [-3.96, +42.37], +4.01 [-1.27, +10.05]; all CIs include 0. The full-set check reproduces the p1_e2 report.
- Not run (user decision, time): the P0+ train judge (2c), the 40-min P0+ test judge (2d), step 4 (p0plus_e2, p0plus_e2_learned), B3. The FollowIR-7B background download (step 1) was not started.
