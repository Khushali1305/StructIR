# StructIR results: `p1_e0`

Parser: file:data/intermediate/structure_P1.jsonl. Evidence: lexical_e0_v1. Weights {'alpha': 1.0, 'beta': 1.0, 'gamma': 1.0, 'delta': 1.0}, UNKNOWN = 0.0 (fixed, not tuned).
Official FollowIR rerank pools (1000 passages/query). 95% paired bootstrap percentile intervals over pairs, 10000 resamples, seed 0. All values x100. Protocol: docs/evaluation_protocol.md.

## robust04 (52 pairs)

Structure differs between the original and changed instruction in 15/52 pairs. Atoms (both variants): {'must': 78, 'must_not': 28, 'conditional': 1}. Fallbacks to B2: 56. TRUE evidence labels: 14283/96000.

| Method | p-MRR (primary) | 95% CI | MAP corrected | 95% CI | MAP paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 14.43 | [10.83, 18.58] | 9.58 |
| B2_bm25_query_plus_instruction | -3.10 | [-9.29, +2.82] | 16.86 | [13.38, 20.97] | 12.07 |
| A0_topic | -1.43 | [-7.10, +3.98] | 16.58 | [12.78, 20.99] | 11.45 |
| A1_topic_must | -1.43 | [-7.48, +4.48] | 17.27 | [13.48, 21.68] | 12.62 |
| A2_topic_must_not | +2.59 | [-3.67, +9.13] | 16.09 | [12.30, 20.52] | 11.30 |
| A3_topic_must_must_not | +0.57 | [-6.61, +7.93] | 16.86 | [13.04, 21.32] | 12.54 |
| A4_full | +0.57 | [-6.61, +7.93] | 16.86 | [13.04, 21.32] | 12.54 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +3.67 | [-3.70, +11.56] | 18/13/21 | -0.00 | [-1.42, +1.65] |
| C2 | A4_full - A0_topic | +2.00 | [-4.97, +9.75] | 17/11/24 | +0.28 | [-1.28, +2.15] |
| C3a | A1_topic_must - A0_topic | -0.01 | [-5.60, +6.48] | 13/9/30 | +0.69 | [-0.76, +2.50] |
| C3b | A2_topic_must_not - A0_topic | +4.02 | [-0.95, +10.18] | 8/4/40 | -0.49 | [-1.00, -0.09] |
| C3c | A3_topic_must_must_not - A0_topic | +2.00 | [-4.97, +9.75] | 17/11/24 | +0.28 | [-1.28, +2.15] |

## news21 (32 pairs)

Structure differs between the original and changed instruction in 13/32 pairs. Atoms (both variants): {'must': 132, 'must_not': 29, 'conditional': 0}. Fallbacks to B2: 25. TRUE evidence labels: 20273/135000.

| Method | p-MRR (primary) | 95% CI | nDCG@5 corrected | 95% CI | nDCG@5 paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 24.23 | [15.97, 33.16] | 12.71 |
| B2_bm25_query_plus_instruction | -2.07 | [-5.77, +1.52] | 36.06 | [27.20, 45.13] | 19.30 |
| A0_topic | -5.44 | [-12.02, +0.75] | 28.79 | [19.62, 38.32] | 17.62 |
| A1_topic_must | -1.65 | [-9.56, +6.45] | 34.69 | [26.82, 42.64] | 17.61 |
| A2_topic_must_not | +5.65 | [-6.32, +18.23] | 27.38 | [18.17, 36.77] | 16.35 |
| A3_topic_must_must_not | +10.71 | [-1.95, +23.50] | 33.28 | [25.50, 41.08] | 16.34 |
| A4_full | +10.71 | [-1.95, +23.50] | 33.28 | [25.50, 41.08] | 16.34 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +12.79 | [-0.38, +26.53] | 17/9/6 | -2.78 | [-8.78, +3.05] |
| C2 | A4_full - A0_topic | +16.16 | [+5.28, +27.54] | 20/6/6 | +4.49 | [-3.14, +11.98] |
| C3a | A1_topic_must - A0_topic | +3.79 | [-2.52, +10.40] | 13/8/11 | +5.90 | [+0.06, +12.23] |
| C3b | A2_topic_must_not - A0_topic | +11.09 | [+2.27, +21.28] | 10/2/20 | -1.41 | [-6.39, +1.55] |
| C3c | A3_topic_must_must_not - A0_topic | +16.16 | [+5.28, +27.54] | 20/6/6 | +4.49 | [-3.14, +11.98] |

## core17 (20 pairs)

Structure differs between the original and changed instruction in 5/20 pairs. Atoms (both variants): {'must': 33, 'must_not': 11, 'conditional': 2}. Fallbacks to B2: 20. TRUE evidence labels: 6974/42000.

| Method | p-MRR (primary) | 95% CI | MAP corrected | 95% CI | MAP paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 13.45 | [7.98, 20.34] | 7.12 |
| B2_bm25_query_plus_instruction | -1.05 | [-9.94, +6.54] | 14.21 | [10.63, 19.28] | 8.07 |
| A0_topic | -1.61 | [-9.97, +6.47] | 15.38 | [10.12, 22.12] | 8.57 |
| A1_topic_must | -0.29 | [-5.58, +5.34] | 15.61 | [11.29, 21.47] | 8.61 |
| A2_topic_must_not | +4.12 | [-7.50, +17.33] | 12.74 | [8.95, 17.74] | 8.07 |
| A3_topic_must_must_not | +6.20 | [-4.64, +19.27] | 14.55 | [10.79, 19.10] | 8.21 |
| A4_full | +6.20 | [-4.64, +19.27] | 14.55 | [10.79, 19.10] | 8.21 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +7.25 | [-6.63, +25.64] | 7/6/7 | +0.34 | [-1.21, +1.96] |
| C2 | A4_full - A0_topic | +7.81 | [-4.40, +21.77] | 7/4/9 | -0.83 | [-4.93, +2.83] |
| C3a | A1_topic_must - A0_topic | +1.33 | [-6.59, +8.34] | 6/4/10 | +0.23 | [-3.80, +3.73] |
| C3b | A2_topic_must_not - A0_topic | +5.73 | [-1.41, +16.47] | 3/1/16 | -2.64 | [-7.41, -0.10] |
| C3c | A3_topic_must_must_not - A0_topic | +7.81 | [-4.40, +21.77] | 7/4/9 | -0.83 | [-4.93, +2.83] |

