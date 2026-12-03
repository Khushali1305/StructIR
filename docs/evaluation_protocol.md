# Evaluation protocol (frozen 2026-12-02, before any StructIR run on real FollowIR data)

This file was written and frozen **before** `scripts/run_structir.py` was first run on the real pools. The A* numbers
reported later must follow it. Changing it afterwards needs a dated entry in `docs/research_log.md`, and the change
must be reported as post hoc.

## 1. Setting
* Data: FollowIR evaluation sets, v1 layout (`jhu-clsp/{robust04,core17,news21}-instructions` at the revisions in
  `scripts/download_datasets.py`), with the qrels read from the `.jsonl` files (audit §7, §11).
* Candidates: the official fixed rerank pool `top_ranked.jsonl` (1000 passages per query). Every method reranks
  exactly this pool for both instruction variants. Candidate recall is 100% by construction (audit §11), so recall
  is not a differentiator in this setting.
* Unit of analysis: the instruction **pair** (52 / 20 / 32 pairs). Original and changed variants are always scored
  independently and kept together.

## 2. Primary metric (pre-declared)
**p-MRR** (FollowIR Eq. 1, macro over pairs, ×100), computed **per dataset**, with ties broken by `(score, doc_id)`
descending (the MTEB 2.x rule). The insertion-order tie-break is reported as a robustness check.

The primary metric is p-MRR because the research question (RQ1, RQ6) is whether rankings respond correctly to
instruction changes. A method that only improves topical ranking does not answer it.

## 3. Secondary metrics
* "Corrected" standard score: ranking under the original instruction scored against the **original** qrels.
  MAP for Robust04 and Core17, nDCG@5 for News21 (paper §3.1).
* "Paper-protocol" standard score: ranking under the original instruction scored against the **changed** qrels.
  It is reported only because it is what the published Table 2 numbers equal (audit §12). It is not used for claims.
* Changed-variant MAP and nDCG@5 are supplementary and are not compared across variants.
* We report no pooled average across datasets as a headline number. An unweighted three-dataset mean is
  shown only for comparison with the paper's "average" column.

## 4. Principal comparisons (pre-declared; only these are interpreted)
| ID | Comparison | Question |
|---|---|---|
| C1 | A4 vs B2 (official query+instruction BM25) | RQ1: does structure beat naive concatenation on the same pool? |
| C2 | A4 vs A0 | Does the structure add anything over the topic alone? |
| C3 | A1, A2, A3 vs A0 | RQ2: incremental value of MUST, MUST_NOT, both |

Everything else (other differences, strata, examples) is exploratory and labelled as such.

## 5. Uncertainty
* 95% paired bootstrap percentile intervals: 10,000 resamples of **pairs** (with replacement, within each dataset),
  seed 0. Each resample keeps both variants of a pair together. Intervals are given for each method's metric and
  for each principal difference.
* A difference is called "clear" only when its 95% interval excludes 0. With 20–52 pairs per dataset and three
  datasets, we do not correct for multiple comparisons. Readers should treat single clear results with caution.

## 6. What must not be tuned on these data
* Scorer weights are fixed at alpha = beta = gamma = delta = 1, with UNKNOWN scored as 0 (neutral). These are the
  documented defaults in `reranking/transparent.py`. No weight, threshold, cue pattern or prompt is chosen by looking
  at qrels or at any metric on these 104 pairs.
* The lexical evidence threshold (E0, `evidence/lexical.py`) is fixed a priori at coverage >= 0.5.
* Disclosed exception: the cue patterns in parser P0+ (`parsing/cue_parser.py`) were written after reading the
  **instruction texts** of the test pairs, without qrels or any metric. That is test-set exposure and is reported as a
  limitation. Parser variants that never saw the test instructions (P0, or the LLM parser P1 with synthetic few-shot
  examples) are the cleaner comparison.

## 7. Structure and evidence variants (must be named in every table)
| Name | Structure | Evidence |
|---|---|---|
| P0 | 4-template rule parser (pre-existing, written before seeing the data) | — |
| P0+ | cue-lexicon parser, see §6 disclosure | — |
| P1 | prompted local LLM (GPU, optional) | — |
| E0 | — | lexical term coverage. TRUE if >= 50% of the atom's content stems occur in the passage, otherwise UNKNOWN (never FALSE) |
| E2 | — | local LLM judge (GPU, optional), prompt `judge_v1` |

A run name has the form `structir_<dataset>_<method>_<parser>_<evidence>_seed0`.
No gold structure exists for the real pairs (there is a single annotator and no adjudication), so the
oracle variant P3 is not run on real data.

## 8. Amendment 2026-12-03 (written before any learned-weight run on the test pairs)
The proposal (PDF) asks for learned weights alpha..delta. They are learned on **FollowIR-train only** (`jhu-clsp/FollowIR-train`,
1,776 labelled (query, instruction, document) examples, apache-2.0), with `scripts/fit_weights.py`: features computed exactly as
at test time, L2 logistic regression with C = 1 (no tuning), weights rescaled so alpha = 1. The procedure was fixed before seeing
any test result with learned weights. No test qrels, metrics or instructions are used to fit or select anything.
* Each learned run uses the same parser and evidence on train and test (P0+/E0 → P0+/E0; P1/E2 → P1/E2).
* Added principal comparisons: C4 = A4 learned vs A4 fixed weights (same parser and evidence), C5 = A4 learned vs B2.
* Primary metric stays p-MRR per dataset, and the standard metric stays secondary.
* Known mismatch: train documents are synthetic and judged singly (1-2 per query), while test pools hold 1000 real passages, so
  the topical feature is normalised over the whole train set rather than a per-query pool.
