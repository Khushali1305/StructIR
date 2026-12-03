# FollowIR reproduction audit (Milestone M0)

Audit date: 2026-10-27. Labels used throughout:
**[VERIFIED-SRC]** read directly in source/paper text retrieved during this audit ·
**[VERIFIED-EXEC]** confirmed by executing official code ·
**[UNVERIFIED]** not checked (reason stated) · **[OBSERVED-DISCREPANCY]** conflict between sources or with the StructIR README.

## 1. Sources and exact versions

| Item | Value | Status |
|---|---|---|
| Paper | arXiv:2403.15246, read as **v3 (7 May 2024)** via arxiv.org/html/2403.15246v3 | VERIFIED-SRC |
| NAACL 2025 proceedings entry / DOI `10.18653/v1/2025.naacl-long.597` (cited in StructIR README) | aclanthology.org was not retrieved | UNVERIFIED |
| Official repo | https://github.com/orionw/FollowIR @ `61ad33e0af1a39bfa08ffb70ffe457d2c0501e6c` (2024-05-08, "Update README.md") | VERIFIED-SRC |
| Repo license | **No LICENSE file in the checked-out tree** | VERIFIED-SRC; license of code therefore unverified |
| MTEB used by official repo | `requirements.txt` pins **both** `mteb==1.7.27` (line 18) **and** `mteb==1.7.64` (line 23), plus `pandas==2.02` | VERIFIED-SRC, [OBSERVED-DISCREPANCY] (conflicting pins; `pip install -r` would fail or resolve arbitrarily) |
| MTEB 1.7.27 sdist | sha256 `5e73fd3f340461b0ce89f6b30b43157f0ceb76eaae3c1df3fcde981702189d6f` | VERIFIED |
| MTEB 2.26.23 wheel (latest on PyPI at audit time) | sha256 `061afd9ba773d52f42dc6d3669ef015712928723a8fe4844119bb1fe1eeb12a1`; requires Python >=3.11 | VERIFIED |
| Official README's stated env | Python 3.9 / conda; `pip install -r requirements.txt` | VERIFIED-SRC; **not executed** (see §6) |

## 2. Benchmark tasks and data locations

All three task names exist in both MTEB versions **[VERIFIED-SRC]**: `Robust04InstructionRetrieval`, `Core17InstructionRetrieval`, `News21InstructionRetrieval` (`main_score="p-MRR"`, license field `MIT`).

| Task | MTEB 1.7.27 dataset @ revision | MTEB 2.26.23 dataset @ revision |
|---|---|---|
| Robust04 | `jhu-clsp/robust04-instructions` @ `a5a1c4fe2bc528ac12e83f8cdf82178da85d2f1d` | `mteb/Robust04InstructionRetrieval` @ `0495a5cb69aa8fa5bca81bd56ac248911c19eeb6` |
| Core17 | `jhu-clsp/core17-instructions` @ `e39ff896cf3efbbdeeb950e6bd7c79f266995b07` | `mteb/Core17InstructionRetrieval` @ `67d8733dd0691f08f34ed9dda5941578cba8d91c` |
| News21 | `jhu-clsp/news21-instructions` @ `e0144086b45fe31ac125e9ac1a83b6a409bb6ca6` | `mteb/News21InstructionRetrieval` @ `c6fffeb9cdd95c1ffa81c62c687b48b56352872b` |

The data itself (corpus, qrels, instructions) has **not been downloaded or inspected** (Hugging Face is unreachable from this sandbox: DNS failure). Everything below about schema comes from loader source, not from data. Whether the 1.7.27-era and 2.x-era datasets contain identical judgments is **UNVERIFIED**; the 2.x HF commit message describes the `-mteb` variant as a restructuring (queries carry both versions, instructions in a separate config, qrels split into default + `qrel_diff`) **[VERIFIED-SRC, HF commit text]**.

### Schemas (from loader/task source)
* **1.7.27** (`AbsTaskInstructionRetrieval.py`): `queries` columns `_id`→`id`, `text`, `instruction_og`, `instruction_changed`, `keywords`, `short_query`; configs `qrels_og`/`qrels_changed` with `query-id, corpus-id, score`; `top_ranked` with `qid, pid`. Evaluation reranks **only the docs in `top_ranked[qid]`**, once per variant, with a per-query call `retriever(cur_docs, {qid: query}, instructions={query: instruction})`.
* **2.26.23**: query ids are suffixed `-og` / `-changed`; separate `qrel_diff` config (`query-id`, `corpus-ids`) lists changed docs; `top_ranked` config; `type="InstructionReranking"`.
* Reranker adapter (official README): `predict` receives tuples `(query, passage, instruction)`; instructions are present for every FollowIR dataset. **[VERIFIED-SRC]** I have not run any adapter.

## 3. What the official evaluation actually is (affects StructIR design)

1. **Fixed-pool reranking, not full retrieval.** Paper §3: the pool contains *all* relevant docs plus the top non-relevant docs chosen by a pool of five models (BM25, BGE-base, E5-base-v2, TART-Contriever, INSTRUCTOR-xl); documents are chunked into **400-word passages with 200-word overlap** and scored by **MaxP**. Full-collection retrieval appears only in Appendix C, where each model is evaluated on a *different* set of changed docs. **[VERIFIED-SRC]**
2. **Standard metrics:** MAP for Robust04 and Core17, nDCG@5 for News21 (paper §3.1). **[VERIFIED-SRC]** Which MAP cutoff the MTEB-reported number corresponds to is **UNVERIFIED** (MTEB emits `map_at_{k}` for several k; `ir_metrics.average_precision` here is untruncated AP).
3. **Standard metrics are reported only for the original instruction** (paper footnote 6: scores are not comparable across different qrels). **[VERIFIED-SRC]**
4. **p-MRR** (paper Eq. 1; MTEB `rank_score`): for each changed document, with `R_og` / `R_new` its ranks under the original / changed instruction, `p = (1/R_og)/(1/R_new) − 1` if `R_og ≥ R_new`, else `1 − (1/R_new)/(1/R_og)`. Range [−1, 1]; positive means the now-non-relevant doc moved *down*. Averaged over a query's changed docs, then over queries (macro). The paper's tables report ×100. **[VERIFIED-SRC + VERIFIED-EXEC]**
5. **"Changed docs"** = docs whose grade differs between original and changed qrels (`create_qrel_diff`, 1.7.27). Despite the name ("newly irrelevant") it tests *any* difference. The code indexes `changed_qrels[qid][doc_id]` directly, so the two qrel files must cover the same docs (our validator enforces this). **[VERIFIED-SRC]**
6. Edit protocol (paper §3): annotators only *add constraints* so relevance can only shrink; only originally-relevant docs are re-judged. **[VERIFIED-SRC]**

## 4. Counts (checked against the StructIR README)
Paper Table 1 "after annotation": **Robust04 52, Core17 20, News21 32** (=104 pairs) with relevant docs/query 19.8 / 32.7 / 19.2. **[VERIFIED-SRC]** README counts match.
[RESOLVED by data, see §11] The released data has 52 / 20 / 32 queries (104 pairs, 208 instruction-query instances), matching Table 1; the paper's "50 sampled / 30 sampled" wording is a sampling statement, not the released count.

## 5. Training/baseline resources
* FollowIR-7B: Mistral-7B-Instruct-v0.2 fine-tuned with LoRA via LLaMA-Factory (paper §5; model card). **[VERIFIED-SRC]** Official-card license **UNVERIFIED** (a third-party GGUF mirror shows apache-2.0; that is not authoritative).
* FollowIR-train: ~1800 instances / ~1200 unique query-instruction pairs from TREC narratives *not in* the FollowIR test sets; docs generated with GPT-3.5-Turbo-1106 and filtered with Mistral-7B-Instruct-v0.2 (paper §5; dataset card). `FollowIR-train-raw` is linked from the official README but its card was **not inspected**. Train/test overlap of narratives is claimed by construction but **not independently checked**.
* BRIGHT, RaFe (README §13): **not audited** in M0.
* Paper results for reference (original-instruction metric / p-MRR×100), Table 2: FollowIR-7B avg score 24.8 / +12.2; BM25 13.2 / −2.1. These are *reference values only*; no comparison is valid until our runs match model, pool, passages, and metric version.

## 6. Environment and blockers (this sandbox)
Python 3.12.3 · 1 CPU · ~3 GB RAM · ~10 GB free disk · **no GPU** · **huggingface.co not resolvable** (egress allow-list). Consequences:
* Cannot download any FollowIR dataset or model → official baselines (M2) are **blocked here**; need a machine with HF access.
* FollowIR-7B (7B params; fp32 ≈ 27 GB per the leaderboard row) cannot be loaded here; a GPU run needs explicit compute approval.
* MTEB was **not installed** (torch stack too heavy for this box); only its source was read/executed in isolation.

## 7. Official-code behaviours found by execution
* **[VERIFIED-EXEC] p-MRR tie-break differs between MTEB versions.** 1.7.27 ranks tied scores by dict insertion order (stable sort on score); 2.26.23 sorts by `(score, doc_id)` descending (their comment cites issue #5092). On fixture cases with ties, results differ (e.g. `random_1`: +0.0981 vs +0.1491). Any p-MRR we report must state which rule it used; `structir.evaluation.pmrr` exposes both and `tests/fixtures/pmrr_official_fixture.json` pins the official outputs (generated by `scripts/make_pmrr_fixture.py` by exec'ing the extracted official functions; source-file sha256 in the fixture).
* **[VERIFIED-EXEC on a mock in the real layout; real-data run pending]** MTEB 1.7.27's `HFDataLoaderInstructions.load` swaps the original/changed qrels. Source: lines 108-111 fill `og_qrels_dict` from `self.changed_qrels` and `changed_qrels_dict` from `self.og_qrels`; `self.og_relevant_docs[split]` / `self.changed_relevant_docs[split]` (lines 305-310) receive them and `evaluate` scores the `"og"` pass against `og_relevant_docs`; no compensating second swap exists. Execution: `scripts/check_mteb_loader.py` extracts the two loader classes verbatim from the checksum-verified sdist and runs them; on correctly labelled input (3 relevant in the original file, 1 in the changed file) the loader returned 1 / 3 (`tests/test_check_mteb_loader.py` pins this). The premise that the HF files themselves are labelled correctly is settled by the real data (§11). Consequence: MTEB 1.7.27's per-variant standard metrics (MAP/nDCG "og" and "changed") are scored against the opposite qrels; **p-MRR is unaffected** (symmetric changed-doc set). StructIR's own evaluator reads the qrels directly and is not affected. **Real-data confirmation (loader_check.json, 2026-10-27):** Robust04 raw original/changed relevant = 1752/1030, loader returned og=1030, changed=1752; Core17 1090/654 -> loader 654/1090. Both SWAPPED. News21: loader returned og=666, changed=1192 (raw .tsv 1192/666), also swapped, but see the next bullet.
* **[VERIFIED-DATA] News21 v1 `qrels_changed/test.tsv` is an incompletely edited copy of `test.jsonl`** (qrels_source_comparison.json, 2026-11-08). All other pairs match exactly: Robust04 and Core17 .tsv == .jsonl == v2 for both variants; News21 .tsv_og == .jsonl_og == v2_og; News21 .jsonl_changed == v2_changed. The only disagreement is News21 changed: 143 (query, doc) rows across 26 of 32 queries, every one a grade 2/4/8/16 in the .tsv that is 0 in the .jsonl and v2 (transitions: 80 x 2->0, 23 x 16->0, 21 x 4->0, 19 x 8->0). So the .tsv applies 526 of the 669 relevant->non-relevant edits (3751 of 4277 rows equal to the original) and omits 143. Which file the HF `qrels_changed` config reads is **unknown**: my script printed the card header truncated at 80 lines, cutting off the `data_files` paths (script bug, now fixed). Decision: StructIR uses the .jsonl / v2 qrels (two files agree; the .tsv is the outlier). For MTEB-1.7.27 comparisons: its News21 changed-doc set would be 526 pairs if it reads the .tsv, 669 if the .jsonl.
* Neither News21 variant reproduces the paper's Table 1 value of 19.2 relevant docs/query (.jsonl: 16.3 changed; .tsv: 20.8 changed). Robust04 (19.8) and Core17 (32.7) match the changed qrels exactly. Cause unknown; do not speculate until the authors' counts are available.

## 7b. Official BM25 baseline (FollowIR repo, models/bm25/evaluate_bm25.py)
VERIFIED-SRC: a new `rank_bm25.BM25Okapi` is built per query over only the ~1000 pool passages (IDF over the pool); cleaning = lowercase, split(" "), drop NLTK English stopwords, Porter-stem, strip `string.punctuation`; query = clean(query) + " " + clean(instruction), for **both** variants; passage = title + " " + text; BM25Okapi defaults. `structir.retrieval.official_bm25.OfficialBM25` replicates it and is tested against the extracted official methods (scores equal to 1e-12). A "B0" query-only variant is our own ablation; it gives p-MRR = 0 by construction.

## 8b. Licensing (dataset cards on disk, 2026-11-08)
* The three v2 cards (`mteb/*InstructionRetrieval`) declare `license: mit`, `annotations_creators: derived`, `source_datasets: jhu-clsp/<task>-instructions-mteb`.
* The three v1 cards (`jhu-clsp/*-instructions`) contain **no license field** in their YAML header.
* The cards say nothing about the underlying TREC / NYT / Washington Post text. An MIT label by the dataset publisher does not settle that. Policy unchanged: data stays local under `data/raw/` (gitignored), never committed or redistributed. FollowIR-train card (read from search results): apache-2.0. FollowIR-7B license still unverified.
* v1 card row counts agree with the data: top_ranked 52,000 / 20,000 / 32,000 rows (=1000 per query), qrels 18,465 / 4,740 / 4,277.

## 8. Discrepancies between the StructIR README and the official protocol
1. README §6.1 plans BM25/dense candidate retrieval with recall@K. The official benchmark is a **fixed rerank pool** (§3.1 above). StructIR's primary FollowIR-comparable runs must reuse the official `top_ranked` pool; BM25-retrieval experiments are a *separate* setting (cf. paper App. C).
2. README §4.2 anticipates restricted corpora. The official route distributes **passages** through MTEB/HF (card license `mit`); the licensing of the underlying TREC/NYT/WaPo text and of the Core17/News21 cards is **UNVERIFIED**. Policy kept: nothing downloaded is committed (`data/raw/` is gitignored; a test asserts `data/` holds no files).
3. README §8.1 asks for per-instruction-variant metrics. The paper reports standard metrics only for the original instruction (footnote 6). Changed-variant MAP/nDCG is therefore *supplementary and not comparable across variants*.
4. README says "do not substitute generic MRR for p-MRR" — consistent; `p_mrr` here follows the official formula (§3.4).

## 9. Commands
**Official (from the official README; NOT executed here):**
```bash
git clone https://github.com/orionw/FollowIR.git && cd FollowIR
conda create -n followir python=3.9 -y && conda activate followir
pip install -r requirements.txt      # NB: conflicting mteb pins + pandas==2.02, see §1
mteb -m $MODEL_NAME -t Robust04InstructionRetrieval   # likewise Core17.../News21...
```
**This repo (executed):** `pip install -e '.[dev]'` · `pytest` · `python scripts/run_smoke.py` · `python scripts/make_pmrr_fixture.py --mteb1 <1.7.27 utils.py> --mteb2 <2.x retrieval_metrics.py>`.

## 10. Open items needed before M2
HF access (or pre-downloaded dataset snapshots) · decision on MTEB version (1.7.27 vs 2.x, given the tie-break and loader differences) · GPU budget for FollowIR-7B · inspect real schemas/counts, resolve §4 and §7 items · confirm licenses of Core17/News21 cards and FollowIR-7B.

## 11. Data inspection results (2026-10-27; `docs/evidence/inspection_report_2026-10-27.json`, produced by `scripts/inspect_followir.py` on the real downloads)
All numbers are VERIFIED from the data. Both MTEB layouts were inspected.

| | Robust04 | Core17 | News21 |
|---|---|---|---|
| Query/instruction pairs (instances = 2x) | 52 | 20 | 32 |
| Judged (query, passage) rows | 18,465 | 4,740 | 4,277 |
| Relevant (grade>0): original / changed | 1,752 / 1,030 | 1,090 / 654 | 1,192 / 523 |
| Changed docs (p-MRR instances) | 722 | 436 | 669 |
| Share of originally relevant docs that flip | 41.2% | 40.0% | 56.1% |
| Grade values | 0,1,2 | 0,1,2 | 0,2,4,8,16 |
| Corpus units | 47,492 | 19,899 | 30,921 |
| Rerank pool per query | 1000 (min=max) | 1000 | 1000 |
| Judged docs / relevant docs / changed docs inside pool | 100% | 100% | 100% |

* Every changed doc is **relevant -> non-relevant (grade drops to 0)**: 0 widening, 0 re-grading, 0 queries without changed docs. Total changed instances: 1,827.
* Original vs changed instruction text differ for every query; no empty instructions; no duplicate query ids.
* **MTEB 1.7.27 and 2.26.23 data agree** on query counts, corpus sizes, relevant counts per variant, and the exact set of changed (query, doc) pairs, for all three tasks (counts and changed sets compared; full byte-level equality of qrels not checked). v2 has exactly 2x the v1 qrels rows (the `-og` / `-changed` suffixed copies).
* The HF `qrels_og` / `qrels_changed` labels are **not** swapped at the data level (original has more relevant docs and matches v2 `-og`).
* **News21 v2 has no separate `instruction` config** (Robust04/Core17 do); in all three, `queries` carries an `instruction` column with `-og`/`-changed` rows, so the instructions are available there. v2 pool sizes were not computed (v1 only).
* Corpus ids carry a `_<n>` suffix (e.g. `FBIS3-10017_1`), i.e. the retrieval units are chunks, and the qrels are keyed by those same ids. The corpus size is close to the union of the pools, so the corpus is only the pooled material, not the full TREC collection.
* **Paper Table 1 cross-check:** relevant docs per query in the *changed* qrels = 19.8 (Robust04) and 32.7 (Core17), exactly the paper's Table 1 values; News21 does not match (data 16.3 changed / 37.2 original vs paper 19.2, unexplained). The paper's per-query figure therefore appears to count post-edit relevance for two of three sets.
* Still UNVERIFIED: dataset-card licenses (the cards are on disk as `README.md` in each folder; not yet read); whether chunks of one parent document share grades; the paper's pool-construction description vs the fixed 1000-per-query pool; the loader's actual runtime behaviour (§7).


## 12. BM25 baseline on real data (user-run, 2026-11-17; `docs/evidence/baseline_run_2026-11-17.txt`)
* **p-MRR reproduces.** Official-style BM25 (B2): Robust04 -3.10, Core17 -1.05, News21 -2.07; average **-2.07 -> -2.1**, equal to the paper's BM25 average (-2.1) at the precision recorded in this audit (per-dataset paper values were not recorded, so only the average is compared). Tie-break choice is immaterial here (insertion-order variant: -3.09, -1.03, -2.07).
* B0 (query only) p-MRR is exactly 0.00, as it must be.
* **Standard-metric gap RESOLVED (diagnostic run 2026-11-17, `docs/evidence/diagnose_standard_metric_2026-11-17.txt`).** Paper Table 2 (arXiv v3), BM25 row: Robust04 MAP 12.1 / p-MRR -3.1; News21 nDCG@5 19.3 / -2.1; Core17 MAP 8.1 / -1.1; average 13.2 / -2.1. Our original-instruction ranking scored against the **changed** qrels gives 12.07, 19.30, 8.07 (average 13.15) -- all three equal the paper at the printed precision. The other plausible combination (changed-instruction ranking vs changed qrels: 13.40, 18.49, 8.75) does not. Scored against the original qrels (what the paper text and footnote 6 describe) we get 16.86, 36.06, 14.21 (average 22.4). Our p-MRR (-3.10, -1.05, -2.07) matches the paper's at rounding on every dataset.
* **Interpretation (BM25 only; other models' rows not checked):** the published standard-metric column equals original-ranking-vs-changed-qrels, which is exactly what the audited MTEB 1.7.27 loader swap (section 7) would produce. That is consistent with those numbers having been produced through the swapped loader, but this audit cannot establish how the authors generated them. The paper text describes the original qrels, so text and Table 2 disagree for BM25.
* The News21 value 19.3 is reproduced with the `.jsonl` changed qrels, which supports using the `.jsonl`/v2 qrels over the `.tsv` (section 7); it does not by itself identify which file the HF config reads.
* **StructIR reporting rule:** every run now reports two standard scores, labelled "paper-protocol" (original ranking vs changed qrels; comparable to the published Table 2) and "corrected" (original ranking vs original qrels). p-MRR is unaffected by this issue. BM25 baseline reproduction (B2) is complete: 3 of 3 standard scores and 3 of 3 p-MRR values match the paper within rounding.

## 13. FollowIR-7B model card (read 2026-12-02)
* `jhu-clsp/FollowIR-7B` @ `4d25d437e38b510c01852070c0731e8f6e1875d1`: license **apache-2.0** (card YAML). Base: Mistral-7B-Instruct-v0.2, LoRA via LLaMA-Factory. **[VERIFIED-SRC]**
* Scoring recipe (card): template `<s> [INST] You are an expert Google searcher, ... Query: {query}\nDocument: {text}\nRelevant (only output one word, either "true" or "false"): [/INST] `, query = query + instruction, score = softmax over the logits of the tokens `false`/`true` at the last position, P(true). Replicated in `scripts/gpu/run_neural_baselines.py` (not executed: no GPU in the cloud session).
* Card-reported p-MRR (x100, MTEB 1.7.27 revisions as in §2): Robust04 13.72, News21 6.26, Core17 16.48. Use as a sanity check for B3.
