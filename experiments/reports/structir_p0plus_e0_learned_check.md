# StructIR results: `p0plus_e0_learned_check`

Parser: P0+ (cue lexicon; test-instruction exposure, see protocol §6). Evidence: lexical_e0_v1. Weights {'alpha': 1.0, 'beta': 0.20344958992297146, 'gamma': 0.17565527612110748, 'delta': 0.06972032934802899} (learned on FollowIR-train: experiments/reports/weights_p0plus_e0.json (sha256 453de87f027f)), UNKNOWN = 0.0.
Official FollowIR rerank pools (1000 passages/query). 95% paired bootstrap percentile intervals over pairs, 10000 resamples, seed 0. All values x100. Protocol: docs/evaluation_protocol.md.

## robust04 (52 pairs)

Structure differs between the original and changed instruction in 34/52 pairs. Atoms (both variants): {'must': 49, 'must_not': 144, 'conditional': 2}. Fallbacks to B2: 0. TRUE evidence labels: 25249/127000.

| Method | p-MRR (primary) | 95% CI | MAP corrected | 95% CI | MAP paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 14.43 | [10.83, 18.58] | 9.58 |
| B2_bm25_query_plus_instruction | -3.10 | [-9.29, +2.82] | 16.86 | [13.38, 20.97] | 12.07 |
| A0_topic | +0.00 | [+0.00, +0.00] | 14.43 | [10.83, 18.58] | 9.58 |
| A1_topic_must | +0.64 | [-0.70, +2.75] | 14.83 | [11.36, 18.77] | 9.96 |
| A2_topic_must_not | +1.99 | [-1.17, +5.50] | 13.09 | [9.69, 16.96] | 9.02 |
| A3_topic_must_must_not | +2.61 | [-0.96, +6.51] | 13.43 | [10.20, 17.08] | 9.39 |
| A4_full | +2.61 | [-0.96, +6.51] | 13.43 | [10.20, 17.08] | 9.39 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +5.71 | [-2.39, +14.15] | 24/28/0 | -3.44 | [-5.64, -1.40] |
| C2 | A4_full - A0_topic | +2.61 | [-0.96, +6.51] | 16/16/20 | -1.00 | [-2.10, -0.05] |
| C3a | A1_topic_must - A0_topic | +0.64 | [-0.70, +2.75] | 4/5/43 | +0.40 | [-0.37, +1.11] |
| C3b | A2_topic_must_not - A0_topic | +1.99 | [-1.17, +5.50] | 13/11/28 | -1.34 | [-2.19, -0.65] |
| C3c | A3_topic_must_must_not - A0_topic | +2.61 | [-0.96, +6.51] | 16/16/20 | -1.00 | [-2.10, -0.05] |

## core17 (20 pairs)

Structure differs between the original and changed instruction in 12/20 pairs. Atoms (both variants): {'must': 14, 'must_not': 47, 'conditional': 0}. Fallbacks to B2: 0. TRUE evidence labels: 6661/39000.

| Method | p-MRR (primary) | 95% CI | MAP corrected | 95% CI | MAP paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 13.45 | [7.98, 20.34] | 7.12 |
| B2_bm25_query_plus_instruction | -1.05 | [-9.94, +6.54] | 14.21 | [10.63, 19.28] | 8.07 |
| A0_topic | +0.00 | [+0.00, +0.00] | 13.45 | [7.98, 20.34] | 7.12 |
| A1_topic_must | +0.17 | [-0.94, +1.37] | 13.70 | [8.18, 20.69] | 7.20 |
| A2_topic_must_not | +8.65 | [+3.35, +15.49] | 12.12 | [7.59, 17.94] | 6.69 |
| A3_topic_must_must_not | +9.28 | [+3.46, +16.57] | 12.79 | [7.77, 19.15] | 6.80 |
| A4_full | +9.28 | [+3.46, +16.57] | 12.79 | [7.77, 19.15] | 6.80 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +10.33 | [-2.47, +26.10] | 10/10/0 | -1.41 | [-4.73, +2.89] |
| C2 | A4_full - A0_topic | +9.28 | [+3.46, +16.57] | 12/1/7 | -0.66 | [-1.66, +0.12] |
| C3a | A1_topic_must - A0_topic | +0.17 | [-0.94, +1.37] | 3/1/16 | +0.25 | [-0.00, +0.53] |
| C3b | A2_topic_must_not - A0_topic | +8.65 | [+3.35, +15.49] | 10/0/10 | -1.33 | [-3.35, -0.11] |
| C3c | A3_topic_must_must_not - A0_topic | +9.28 | [+3.46, +16.57] | 12/1/7 | -0.66 | [-1.66, +0.12] |

## news21 (32 pairs)

Structure differs between the original and changed instruction in 27/32 pairs. Atoms (both variants): {'must': 14, 'must_not': 51, 'conditional': 0}. Fallbacks to B2: 0. TRUE evidence labels: 9752/48000.

| Method | p-MRR (primary) | 95% CI | nDCG@5 corrected | 95% CI | nDCG@5 paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 24.23 | [15.97, 33.16] | 12.71 |
| B2_bm25_query_plus_instruction | -2.07 | [-5.77, +1.52] | 36.06 | [27.20, 45.13] | 19.30 |
| A0_topic | +0.00 | [+0.00, +0.00] | 24.23 | [15.97, 33.16] | 12.71 |
| A1_topic_must | -1.20 | [-6.06, +3.30] | 24.23 | [15.97, 33.16] | 12.71 |
| A2_topic_must_not | +9.21 | [+3.31, +15.74] | 23.59 | [15.60, 32.38] | 12.18 |
| A3_topic_must_must_not | +7.62 | [-0.07, +15.39] | 23.59 | [15.60, 32.38] | 12.18 |
| A4_full | +7.62 | [-0.07, +15.39] | 23.59 | [15.60, 32.38] | 12.18 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +9.70 | [+1.03, +19.08] | 17/15/0 | -12.47 | [-22.22, -2.95] |
| C2 | A4_full - A0_topic | +7.62 | [-0.07, +15.39] | 17/9/6 | -0.64 | [-1.70, +0.17] |
| C3a | A1_topic_must - A0_topic | -1.20 | [-6.06, +3.30] | 6/6/20 | +0.00 | [+0.00, +0.00] |
| C3b | A2_topic_must_not - A0_topic | +9.21 | [+3.31, +15.74] | 11/3/18 | -0.64 | [-1.70, +0.17] |
| C3c | A3_topic_must_must_not - A0_topic | +7.62 | [-0.07, +15.39] | 17/9/6 | -0.64 | [-1.70, +0.17] |

