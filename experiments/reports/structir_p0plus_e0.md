# StructIR results: `p0plus_e0`

Parser: P0+ (cue lexicon; test-instruction exposure, see protocol §6). Evidence: lexical_e0_v1. Weights {'alpha': 1.0, 'beta': 1.0, 'gamma': 1.0, 'delta': 1.0}, UNKNOWN = 0.0 (fixed, not tuned).
Official FollowIR rerank pools (1000 passages/query). 95% paired bootstrap percentile intervals over pairs, 10000 resamples, seed 0. All values x100. Protocol: docs/evaluation_protocol.md.

## robust04 (52 pairs)

Structure differs between the original and changed instruction in 34/52 pairs. Atoms (both variants): {'must': 49, 'must_not': 144, 'conditional': 2}. Fallbacks to B2: 0. TRUE evidence labels: 25249/127000.

| Method | p-MRR (primary) | 95% CI | MAP corrected | 95% CI | MAP paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 14.43 | [10.83, 18.58] | 9.58 |
| B2_bm25_query_plus_instruction | -3.10 | [-9.29, +2.82] | 16.86 | [13.38, 20.97] | 12.07 |
| A0_topic | +0.00 | [+0.00, +0.00] | 14.43 | [10.83, 18.58] | 9.58 |
| A1_topic_must | -0.02 | [-2.09, +2.59] | 15.01 | [11.59, 18.89] | 10.08 |
| A2_topic_must_not | +3.34 | [-2.00, +9.04] | 10.71 | [7.51, 14.39] | 7.78 |
| A3_topic_must_must_not | +3.36 | [-2.43, +9.47] | 11.41 | [8.42, 14.84] | 8.33 |
| A4_full | +3.36 | [-2.43, +9.47] | 11.41 | [8.42, 14.84] | 8.33 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +6.46 | [-3.59, +16.87] | 25/27/0 | -5.45 | [-8.29, -2.82] |
| C2 | A4_full - A0_topic | +3.36 | [-2.43, +9.47] | 15/16/21 | -3.02 | [-5.89, -0.69] |
| C3a | A1_topic_must - A0_topic | -0.02 | [-2.09, +2.59] | 3/6/43 | +0.58 | [-0.76, +1.86] |
| C3b | A2_topic_must_not - A0_topic | +3.34 | [-2.00, +9.04] | 13/11/28 | -3.72 | [-6.38, -1.70] |
| C3c | A3_topic_must_must_not - A0_topic | +3.36 | [-2.43, +9.47] | 15/16/21 | -3.02 | [-5.89, -0.69] |

## core17 (20 pairs)

Structure differs between the original and changed instruction in 12/20 pairs. Atoms (both variants): {'must': 14, 'must_not': 47, 'conditional': 0}. Fallbacks to B2: 0. TRUE evidence labels: 6661/39000.

| Method | p-MRR (primary) | 95% CI | MAP corrected | 95% CI | MAP paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 13.45 | [7.98, 20.34] | 7.12 |
| B2_bm25_query_plus_instruction | -1.05 | [-9.94, +6.54] | 14.21 | [10.63, 19.28] | 8.07 |
| A0_topic | +0.00 | [+0.00, +0.00] | 13.45 | [7.98, 20.34] | 7.12 |
| A1_topic_must | +0.66 | [-0.56, +2.22] | 13.59 | [8.21, 20.62] | 7.22 |
| A2_topic_must_not | +16.65 | [+7.75, +27.50] | 10.27 | [6.72, 15.47] | 6.32 |
| A3_topic_must_must_not | +18.26 | [+7.90, +30.66] | 11.99 | [7.34, 18.07] | 6.47 |
| A4_full | +18.26 | [+7.90, +30.66] | 11.99 | [7.34, 18.07] | 6.47 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +19.31 | [+2.39, +39.37] | 11/9/0 | -2.22 | [-5.55, +2.06] |
| C2 | A4_full - A0_topic | +18.26 | [+7.90, +30.66] | 12/1/7 | -1.47 | [-3.17, -0.07] |
| C3a | A1_topic_must - A0_topic | +0.66 | [-0.56, +2.22] | 3/1/16 | +0.14 | [-0.56, +0.77] |
| C3b | A2_topic_must_not - A0_topic | +16.65 | [+7.75, +27.50] | 10/0/10 | -3.19 | [-8.15, -0.32] |
| C3c | A3_topic_must_must_not - A0_topic | +18.26 | [+7.90, +30.66] | 12/1/7 | -1.47 | [-3.17, -0.07] |

## news21 (32 pairs)

Structure differs between the original and changed instruction in 27/32 pairs. Atoms (both variants): {'must': 14, 'must_not': 51, 'conditional': 0}. Fallbacks to B2: 0. TRUE evidence labels: 9752/48000.

| Method | p-MRR (primary) | 95% CI | nDCG@5 corrected | 95% CI | nDCG@5 paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 24.23 | [15.97, 33.16] | 12.71 |
| B2_bm25_query_plus_instruction | -2.07 | [-5.77, +1.52] | 36.06 | [27.20, 45.13] | 19.30 |
| A0_topic | +0.00 | [+0.00, +0.00] | 24.23 | [15.97, 33.16] | 12.71 |
| A1_topic_must | +0.05 | [-7.44, +7.37] | 24.23 | [15.97, 33.16] | 12.71 |
| A2_topic_must_not | +16.73 | [+5.85, +28.63] | 18.94 | [11.45, 27.09] | 8.32 |
| A3_topic_must_must_not | +15.49 | [+1.72, +29.24] | 18.94 | [11.45, 27.09] | 8.32 |
| A4_full | +15.49 | [+1.72, +29.24] | 18.94 | [11.45, 27.09] | 8.32 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +17.56 | [+3.36, +32.14] | 17/15/0 | -17.12 | [-27.53, -7.45] |
| C2 | A4_full - A0_topic | +15.49 | [+1.72, +29.24] | 17/9/6 | -5.29 | [-11.24, -0.77] |
| C3a | A1_topic_must - A0_topic | +0.05 | [-7.44, +7.37] | 6/6/20 | +0.00 | [+0.00, +0.00] |
| C3b | A2_topic_must_not - A0_topic | +16.73 | [+5.85, +28.63] | 11/3/18 | -5.29 | [-11.24, -0.77] |
| C3c | A3_topic_must_must_not - A0_topic | +15.49 | [+1.72, +29.24] | 17/9/6 | -5.29 | [-11.24, -0.77] |

