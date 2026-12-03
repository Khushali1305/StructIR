# StructIR results: `p1_e2`

Parser: file:data/intermediate/structure_P1.jsonl. Evidence: file:data/intermediate/evidence_E2_P1.jsonl,data/intermediate/evidence_E2_P1_robust04.jsonl. Weights {'alpha': 1.0, 'beta': 1.0, 'gamma': 1.0, 'delta': 1.0}, UNKNOWN = 0.0 (fixed, not tuned).
Official FollowIR rerank pools (1000 passages/query). 95% paired bootstrap percentile intervals over pairs, 10000 resamples, seed 0. All values x100. Protocol: docs/evaluation_protocol.md.

## robust04 (52 pairs)

Structure differs between the original and changed instruction in 15/52 pairs. Atoms (both variants): {'must': 78, 'must_not': 28, 'conditional': 1}. Fallbacks to B2: 56. TRUE evidence labels: 4819/96000.

| Method | p-MRR (primary) | 95% CI | MAP corrected | 95% CI | MAP paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 14.43 | [10.83, 18.58] | 9.58 |
| B2_bm25_query_plus_instruction | -3.10 | [-9.29, +2.82] | 16.86 | [13.38, 20.97] | 12.07 |
| A0_topic | -1.43 | [-7.10, +3.98] | 16.58 | [12.78, 20.99] | 11.45 |
| A1_topic_must | +0.23 | [-6.50, +6.79] | 21.42 | [17.13, 26.16] | 15.38 |
| A2_topic_must_not | +0.60 | [-5.01, +6.19] | 16.54 | [12.74, 20.94] | 11.42 |
| A3_topic_must_must_not | +1.96 | [-5.13, +8.71] | 21.41 | [17.11, 26.18] | 15.36 |
| A4_full | +1.73 | [-5.28, +8.44] | 21.36 | [17.06, 26.13] | 15.34 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +4.83 | [-2.44, +11.95] | 19/12/21 | +4.50 | [+1.76, +7.61] |
| C2 | A4_full - A0_topic | +3.15 | [-3.88, +9.45] | 15/13/24 | +4.78 | [+2.27, +7.63] |
| C3a | A1_topic_must - A0_topic | +1.66 | [-5.17, +7.57] | 12/10/30 | +4.84 | [+2.35, +7.67] |
| C3b | A2_topic_must_not - A0_topic | +2.03 | [-1.20, +6.06] | 7/6/39 | -0.04 | [-0.11, +0.00] |
| C3c | A3_topic_must_must_not - A0_topic | +3.39 | [-3.78, +9.70] | 15/13/24 | +4.83 | [+2.32, +7.68] |

## news21 (32 pairs)

Structure differs between the original and changed instruction in 13/32 pairs. Atoms (both variants): {'must': 132, 'must_not': 29, 'conditional': 0}. Fallbacks to B2: 25. TRUE evidence labels: 4972/135000.

| Method | p-MRR (primary) | 95% CI | nDCG@5 corrected | 95% CI | nDCG@5 paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 24.23 | [15.97, 33.16] | 12.71 |
| B2_bm25_query_plus_instruction | -2.07 | [-5.77, +1.52] | 36.06 | [27.20, 45.13] | 19.30 |
| A0_topic | -5.44 | [-12.02, +0.75] | 28.79 | [19.62, 38.32] | 17.62 |
| A1_topic_must | -4.40 | [-11.05, +1.93] | 43.64 | [33.80, 53.73] | 26.19 |
| A2_topic_must_not | -4.19 | [-12.14, +3.25] | 28.91 | [19.63, 38.53] | 17.94 |
| A3_topic_must_must_not | -2.70 | [-9.84, +4.00] | 44.12 | [33.94, 54.46] | 26.73 |
| A4_full | -2.70 | [-9.84, +4.00] | 44.12 | [33.94, 54.46] | 26.73 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | -0.63 | [-7.62, +6.15] | 12/14/6 | +8.06 | [+0.34, +15.69] |
| C2 | A4_full - A0_topic | +2.74 | [-3.67, +9.56] | 11/15/6 | +15.33 | [+8.35, +23.18] |
| C3a | A1_topic_must - A0_topic | +1.05 | [-6.00, +8.40] | 9/12/11 | +14.85 | [+7.90, +22.72] |
| C3b | A2_topic_must_not - A0_topic | +1.25 | [-1.58, +4.33] | 6/5/21 | +0.12 | [-0.21, +0.45] |
| C3c | A3_topic_must_must_not - A0_topic | +2.74 | [-3.67, +9.56] | 11/15/6 | +15.33 | [+8.35, +23.18] |

## core17 (20 pairs)

Structure differs between the original and changed instruction in 5/20 pairs. Atoms (both variants): {'must': 33, 'must_not': 11, 'conditional': 2}. Fallbacks to B2: 20. TRUE evidence labels: 1642/42000.

| Method | p-MRR (primary) | 95% CI | MAP corrected | 95% CI | MAP paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 13.45 | [7.98, 20.34] | 7.12 |
| B2_bm25_query_plus_instruction | -1.05 | [-9.94, +6.54] | 14.21 | [10.63, 19.28] | 8.07 |
| A0_topic | -1.61 | [-9.97, +6.47] | 15.38 | [10.12, 22.12] | 8.57 |
| A1_topic_must | +1.36 | [-4.16, +7.23] | 20.05 | [15.37, 25.15] | 11.52 |
| A2_topic_must_not | +0.97 | [-12.52, +15.36] | 14.84 | [9.64, 21.55] | 8.55 |
| A3_topic_must_must_not | +5.34 | [-6.19, +18.04] | 19.59 | [14.81, 24.82] | 11.50 |
| A4_full | +5.34 | [-6.19, +18.04] | 19.60 | [14.83, 24.83] | 11.51 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +6.39 | [-7.19, +24.31] | 6/7/7 | +5.39 | [+1.33, +9.54] |
| C2 | A4_full - A0_topic | +6.96 | [-4.24, +19.72] | 8/4/8 | +4.22 | [+0.17, +8.52] |
| C3a | A1_topic_must - A0_topic | +2.97 | [-3.51, +9.97] | 6/4/10 | +4.67 | [+0.77, +8.76] |
| C3b | A2_topic_must_not - A0_topic | +2.58 | [-7.14, +14.57] | 3/2/15 | -0.53 | [-1.53, +0.00] |
| C3c | A3_topic_must_must_not - A0_topic | +6.96 | [-4.24, +19.72] | 8/4/8 | +4.21 | [+0.16, +8.49] |

