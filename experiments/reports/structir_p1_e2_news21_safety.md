# StructIR results: `p1_e2_news21_safety`

Parser: file:data/intermediate/structure_P1.jsonl. Evidence: file:data/intermediate/evidence_E2_P1.jsonl. Weights {'alpha': 1.0, 'beta': 1.0, 'gamma': 1.0, 'delta': 1.0}, UNKNOWN = 0.0 (fixed, not tuned).
Official FollowIR rerank pools (1000 passages/query). 95% paired bootstrap percentile intervals over pairs, 10000 resamples, seed 0. All values x100. Protocol: docs/evaluation_protocol.md.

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

