# StructIR results: `p0_e0`

Parser: P0 (4 templates). Evidence: lexical_e0_v1. Weights {'alpha': 1.0, 'beta': 1.0, 'gamma': 1.0, 'delta': 1.0}, UNKNOWN = 0.0 (fixed, not tuned).
Official FollowIR rerank pools (1000 passages/query). 95% paired bootstrap percentile intervals over pairs, 10000 resamples, seed 0. All values x100. Protocol: docs/evaluation_protocol.md.

## robust04 (52 pairs)

Structure differs between the original and changed instruction in 12/52 pairs. Atoms (both variants): {'must': 32, 'must_not': 40, 'conditional': 0}. Fallbacks to B2: 0. TRUE evidence labels: 5968/48000.

| Method | p-MRR (primary) | 95% CI | MAP corrected | 95% CI | MAP paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 14.43 | [10.83, 18.58] | 9.58 |
| B2_bm25_query_plus_instruction | -3.10 | [-9.29, +2.82] | 16.86 | [13.38, 20.97] | 12.07 |
| A0_topic | +0.00 | [+0.00, +0.00] | 14.43 | [10.83, 18.58] | 9.58 |
| A1_topic_must | -1.69 | [-3.79, -0.21] | 14.48 | [11.11, 18.37] | 9.72 |
| A2_topic_must_not | -0.30 | [-0.75, +0.02] | 12.30 | [9.17, 15.97] | 8.78 |
| A3_topic_must_must_not | -1.46 | [-3.26, -0.25] | 12.28 | [9.36, 15.61] | 8.90 |
| A4_full | -1.46 | [-3.26, -0.25] | 12.28 | [9.36, 15.61] | 8.90 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +1.64 | [-4.70, +8.14] | 22/30/0 | -4.58 | [-7.28, -2.07] |
| C2 | A4_full - A0_topic | -1.46 | [-3.26, -0.25] | 3/8/41 | -2.15 | [-4.80, -0.15] |
| C3a | A1_topic_must - A0_topic | -1.69 | [-3.79, -0.21] | 1/6/45 | +0.05 | [-1.17, +1.15] |
| C3b | A2_topic_must_not - A0_topic | -0.30 | [-0.75, +0.02] | 1/4/47 | -2.13 | [-4.59, -0.49] |
| C3c | A3_topic_must_must_not - A0_topic | -1.46 | [-3.26, -0.25] | 3/8/41 | -2.15 | [-4.80, -0.15] |

## core17 (20 pairs)

Structure differs between the original and changed instruction in 3/20 pairs. Atoms (both variants): {'must': 8, 'must_not': 12, 'conditional': 0}. Fallbacks to B2: 0. TRUE evidence labels: 1039/12000.

| Method | p-MRR (primary) | 95% CI | MAP corrected | 95% CI | MAP paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 13.45 | [7.98, 20.34] | 7.12 |
| B2_bm25_query_plus_instruction | -1.05 | [-9.94, +6.54] | 14.21 | [10.63, 19.28] | 8.07 |
| A0_topic | +0.00 | [+0.00, +0.00] | 13.45 | [7.98, 20.34] | 7.12 |
| A1_topic_must | -0.01 | [-0.04, +0.00] | 13.46 | [8.15, 20.33] | 7.35 |
| A2_topic_must_not | +4.24 | [+0.00, +10.80] | 13.10 | [7.64, 20.07] | 6.94 |
| A3_topic_must_must_not | +4.23 | [-0.03, +10.78] | 13.11 | [7.77, 20.01] | 7.17 |
| A4_full | +4.23 | [-0.03, +10.78] | 13.11 | [7.77, 20.01] | 7.17 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +5.28 | [-5.37, +17.52] | 7/12/1 | -1.10 | [-4.37, +3.05] |
| C2 | A4_full - A0_topic | +4.23 | [-0.03, +10.78] | 2/1/17 | -0.34 | [-1.08, +0.33] |
| C3a | A1_topic_must - A0_topic | -0.01 | [-0.04, +0.00] | 0/1/19 | +0.00 | [-0.66, +0.59] |
| C3b | A2_topic_must_not - A0_topic | +4.24 | [+0.00, +10.80] | 2/0/18 | -0.35 | [-0.74, -0.01] |
| C3c | A3_topic_must_must_not - A0_topic | +4.23 | [-0.03, +10.78] | 2/1/17 | -0.34 | [-1.08, +0.33] |

## news21 (32 pairs)

Structure differs between the original and changed instruction in 6/32 pairs. Atoms (both variants): {'must': 4, 'must_not': 14, 'conditional': 0}. Fallbacks to B2: 0. TRUE evidence labels: 1101/12000.

| Method | p-MRR (primary) | 95% CI | nDCG@5 corrected | 95% CI | nDCG@5 paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 24.23 | [15.97, 33.16] | 12.71 |
| B2_bm25_query_plus_instruction | -2.07 | [-5.77, +1.52] | 36.06 | [27.20, 45.13] | 19.30 |
| A0_topic | +0.00 | [+0.00, +0.00] | 24.23 | [15.97, 33.16] | 12.71 |
| A1_topic_must | +0.30 | [-3.75, +3.80] | 24.23 | [15.97, 33.16] | 12.71 |
| A2_topic_must_not | +0.22 | [+0.00, +0.65] | 24.26 | [16.02, 33.27] | 12.71 |
| A3_topic_must_must_not | +0.52 | [-3.67, +4.02] | 24.26 | [16.02, 33.27] | 12.71 |
| A4_full | +0.52 | [-3.67, +4.02] | 24.26 | [16.02, 33.27] | 12.71 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +2.59 | [-1.98, +6.88] | 18/14/0 | -11.80 | [-21.51, -2.31] |
| C2 | A4_full - A0_topic | +0.52 | [-3.67, +4.02] | 4/1/27 | +0.02 | [-0.31, +0.38] |
| C3a | A1_topic_must - A0_topic | +0.30 | [-3.75, +3.80] | 3/1/28 | +0.00 | [+0.00, +0.00] |
| C3b | A2_topic_must_not - A0_topic | +0.22 | [+0.00, +0.65] | 1/0/31 | +0.02 | [-0.31, +0.38] |
| C3c | A3_topic_must_must_not - A0_topic | +0.52 | [-3.67, +4.02] | 4/1/27 | +0.02 | [-0.31, +0.38] |

