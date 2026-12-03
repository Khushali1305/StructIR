# StructIR results: `p1_e2_learned`

Parser: file:data/intermediate/structure_P1.jsonl. Evidence: file:data/intermediate/evidence_E2_P1.jsonl,data/intermediate/evidence_E2_P1_robust04.jsonl. Weights {'alpha': 1.0, 'beta': 1.9692742889767423, 'gamma': -0.016973102664494148, 'delta': -0.01577541547437834} (learned on FollowIR-train: experiments/reports/weights_p1_e2.json (sha256 83cb8eb52cb6)), UNKNOWN = 0.0.
Official FollowIR rerank pools (1000 passages/query). 95% paired bootstrap percentile intervals over pairs, 10000 resamples, seed 0. All values x100. Protocol: docs/evaluation_protocol.md.

## robust04 (52 pairs)

Structure differs between the original and changed instruction in 15/52 pairs. Atoms (both variants): {'must': 78, 'must_not': 28, 'conditional': 1}. Fallbacks to B2: 56. TRUE evidence labels: 4819/96000.

| Method | p-MRR (primary) | 95% CI | MAP corrected | 95% CI | MAP paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 14.43 | [10.83, 18.58] | 9.58 |
| B2_bm25_query_plus_instruction | -3.10 | [-9.29, +2.82] | 16.86 | [13.38, 20.97] | 12.07 |
| A0_topic | -1.43 | [-7.10, +3.98] | 16.58 | [12.78, 20.99] | 11.45 |
| A1_topic_must | +0.87 | [-6.06, +7.53] | 21.34 | [17.05, 26.12] | 15.29 |
| A2_topic_must_not | -1.66 | [-7.38, +3.76] | 16.58 | [12.79, 20.99] | 11.46 |
| A3_topic_must_must_not | +0.50 | [-6.39, +7.18] | 21.34 | [17.05, 26.12] | 15.30 |
| A4_full | +0.50 | [-6.39, +7.19] | 21.34 | [17.05, 26.12] | 15.30 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +3.61 | [-3.90, +10.89] | 20/11/21 | +4.48 | [+1.73, +7.58] |
| C2 | A4_full - A0_topic | +1.93 | [-5.19, +8.17] | 14/14/24 | +4.76 | [+2.25, +7.62] |
| C3a | A1_topic_must - A0_topic | +2.30 | [-4.77, +8.42] | 12/10/30 | +4.76 | [+2.25, +7.63] |
| C3b | A2_topic_must_not - A0_topic | -0.23 | [-0.98, +0.35] | 5/6/41 | +0.00 | [-0.00, +0.01] |
| C3c | A3_topic_must_must_not - A0_topic | +1.92 | [-5.20, +8.17] | 14/14/24 | +4.76 | [+2.25, +7.62] |

## core17 (20 pairs)

Structure differs between the original and changed instruction in 5/20 pairs. Atoms (both variants): {'must': 33, 'must_not': 11, 'conditional': 2}. Fallbacks to B2: 20. TRUE evidence labels: 1642/42000.

| Method | p-MRR (primary) | 95% CI | MAP corrected | 95% CI | MAP paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 13.45 | [7.98, 20.34] | 7.12 |
| B2_bm25_query_plus_instruction | -1.05 | [-9.94, +6.54] | 14.21 | [10.63, 19.28] | 8.07 |
| A0_topic | -1.61 | [-9.97, +6.47] | 15.38 | [10.12, 22.12] | 8.57 |
| A1_topic_must | +0.51 | [-4.77, +6.14] | 19.85 | [15.35, 24.78] | 11.59 |
| A2_topic_must_not | -2.09 | [-10.64, +6.12] | 15.42 | [10.14, 22.14] | 8.56 |
| A3_topic_must_must_not | +0.59 | [-4.62, +6.14] | 19.89 | [15.38, 24.82] | 11.59 |
| A4_full | +0.59 | [-4.62, +6.14] | 19.89 | [15.38, 24.82] | 11.59 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +1.64 | [-4.87, +9.56] | 5/8/7 | +5.68 | [+2.29, +9.23] |
| C2 | A4_full - A0_topic | +2.20 | [-4.16, +9.06] | 6/6/8 | +4.51 | [+0.63, +8.66] |
| C3a | A1_topic_must - A0_topic | +2.13 | [-4.12, +8.92] | 5/5/10 | +4.47 | [+0.59, +8.61] |
| C3b | A2_topic_must_not - A0_topic | -0.47 | [-2.42, +0.79] | 2/3/15 | +0.04 | [-0.02, +0.15] |
| C3c | A3_topic_must_must_not - A0_topic | +2.20 | [-4.16, +9.06] | 6/6/8 | +4.51 | [+0.63, +8.66] |

## news21 (32 pairs)

Structure differs between the original and changed instruction in 13/32 pairs. Atoms (both variants): {'must': 132, 'must_not': 29, 'conditional': 0}. Fallbacks to B2: 25. TRUE evidence labels: 4972/135000.

| Method | p-MRR (primary) | 95% CI | nDCG@5 corrected | 95% CI | nDCG@5 paper-protocol |
|---|---:|---|---:|---|---:|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 24.23 | [15.97, 33.16] | 12.71 |
| B2_bm25_query_plus_instruction | -2.07 | [-5.77, +1.52] | 36.06 | [27.20, 45.13] | 19.30 |
| A0_topic | -5.44 | [-12.02, +0.75] | 28.79 | [19.62, 38.32] | 17.62 |
| A1_topic_must | -4.69 | [-11.56, +1.74] | 44.31 | [34.44, 54.45] | 26.56 |
| A2_topic_must_not | -5.05 | [-11.55, +1.08] | 28.79 | [19.62, 38.32] | 17.69 |
| A3_topic_must_must_not | -4.57 | [-11.40, +1.78] | 44.31 | [34.44, 54.45] | 26.56 |
| A4_full | -4.57 | [-11.40, +1.78] | 44.31 | [34.44, 54.45] | 26.56 |

Principal comparisons (difference a - b; wins/losses/ties over pairs):

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | -2.50 | [-8.05, +3.02] | 10/16/6 | +8.25 | [+1.80, +15.15] |
| C2 | A4_full - A0_topic | +0.87 | [-6.28, +8.50] | 14/12/6 | +15.52 | [+8.16, +23.75] |
| C3a | A1_topic_must - A0_topic | +0.75 | [-6.39, +8.29] | 11/10/11 | +15.52 | [+8.16, +23.75] |
| C3b | A2_topic_must_not - A0_topic | +0.40 | [-0.05, +0.92] | 8/3/21 | +0.00 | [+0.00, +0.00] |
| C3c | A3_topic_must_must_not - A0_topic | +0.87 | [-6.28, +8.50] | 14/12/6 | +15.52 | [+8.16, +23.75] |

