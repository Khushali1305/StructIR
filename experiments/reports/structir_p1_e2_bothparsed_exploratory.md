# EXPLORATORY, defined after seeing results: `p1_e2` on pairs where both og and changed parsed (P1)

Subset from data/intermediate/structure_P1.jsonl (pairs with both an `og` and a `changed` structure). Re-scored from the existing per_topic.jsonl of each run; same paired percentile bootstrap as run_structir.py (10000 resamples, seed 0). All values x100. Not part of the frozen protocol; no decision rule.

## robust04: 17/52 pairs

Full-set check (all 52 pairs): A4 p-MRR +1.73 [-5.28, +8.44].

| Method | p-MRR | 95% CI | MAP corrected | 95% CI |
|---|---:|---|---:|---|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 13.61 | [8.72, 19.53] |
| B2_bm25_query_plus_instruction | -3.42 | [-13.82, +5.76] | 14.27 | [11.33, 17.25] |
| A0_topic | +0.00 | [+0.00, +0.00] | 13.61 | [8.72, 19.53] |
| A1_topic_must | +4.60 | [-5.62, +15.43] | 25.97 | [19.04, 33.59] |
| A2_topic_must_not | +1.44 | [-5.85, +10.09] | 13.49 | [8.56, 19.43] |
| A3_topic_must_must_not | +9.04 | [-2.84, +21.48] | 25.94 | [18.94, 33.61] |
| A4_full | +9.04 | [-2.84, +21.48] | 25.94 | [18.94, 33.61] |

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +12.46 | [-2.33, +27.39] | 11/6/0 | +11.66 | [+4.69, +19.32] |
| C2 | A4_full - A0_topic | +9.04 | [-2.84, +21.48] | 8/6/3 | +12.32 | [+6.40, +19.07] |
| C3a | A1_topic_must - A0_topic | +4.60 | [-5.62, +15.43] | 5/3/9 | +12.36 | [+6.48, +19.09] |
| C3b | A2_topic_must_not - A0_topic | +1.44 | [-5.85, +10.09] | 4/4/9 | -0.12 | [-0.33, +0.01] |
| C3c | A3_topic_must_must_not - A0_topic | +9.04 | [-2.84, +21.48] | 8/6/3 | +12.32 | [+6.40, +19.07] |

## core17: 7/20 pairs

Full-set check (all 20 pairs): A4 p-MRR +5.34 [-6.19, +18.04].

| Method | p-MRR | 95% CI | MAP corrected | 95% CI |
|---|---:|---|---:|---|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 17.88 | [8.00, 31.57] |
| B2_bm25_query_plus_instruction | -1.51 | [-23.16, +14.55] | 16.06 | [8.38, 28.68] |
| A0_topic | +0.00 | [+0.00, +0.00] | 17.88 | [8.00, 31.57] |
| A1_topic_must | -1.52 | [-6.88, +4.24] | 26.05 | [18.52, 34.61] |
| A2_topic_must_not | +13.64 | [-9.39, +41.63] | 17.67 | [8.00, 30.95] |
| A3_topic_must_must_not | +16.65 | [-3.96, +42.37] | 26.18 | [18.68, 34.78] |
| A4_full | +16.65 | [-3.96, +42.37] | 26.22 | [18.71, 34.78] |

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +18.16 | [-14.62, +63.00] | 2/5/0 | +10.16 | [+2.75, +17.19] |
| C2 | A4_full - A0_topic | +16.65 | [-3.96, +42.37] | 4/2/1 | +8.34 | [+1.12, +14.05] |
| C3a | A1_topic_must - A0_topic | -1.52 | [-6.88, +4.24] | 1/3/3 | +8.17 | [+0.92, +13.92] |
| C3b | A2_topic_must_not - A0_topic | +13.64 | [-9.39, +41.63] | 3/1/3 | -0.21 | [-0.63, +0.01] |
| C3c | A3_topic_must_must_not - A0_topic | +16.65 | [-3.96, +42.37] | 4/2/1 | +8.30 | [+1.08, +14.05] |

## news21: 13/32 pairs

Full-set check (all 32 pairs): A4 p-MRR -2.70 [-9.84, +4.00].

| Method | p-MRR | 95% CI | nDCG@5 corrected | 95% CI |
|---|---:|---|---:|---|
| B0_bm25_query | +0.00 | [+0.00, +0.00] | 27.79 | [14.36, 42.77] |
| B2_bm25_query_plus_instruction | -3.20 | [-10.51, +2.60] | 41.17 | [30.40, 52.27] |
| A0_topic | +0.00 | [+0.00, +0.00] | 27.79 | [14.36, 42.77] |
| A1_topic_must | -3.50 | [-12.41, +2.33] | 46.39 | [32.43, 61.64] |
| A2_topic_must_not | +5.94 | [+1.28, +11.72] | 27.95 | [14.11, 43.25] |
| A3_topic_must_must_not | +4.01 | [-1.27, +10.05] | 47.33 | [32.43, 63.53] |
| A4_full | +4.01 | [-1.27, +10.05] | 47.33 | [32.43, 63.53] |

| ID | a - b | p-MRR diff | 95% CI | W/L/T | std diff | 95% CI |
|---|---|---:|---|---|---:|---|
| C1 | A4_full - B2_bm25_query_plus_instruction | +7.21 | [-0.67, +16.12] | 6/7/0 | +6.16 | [-9.54, +21.32] |
| C2 | A4_full - A0_topic | +4.01 | [-1.27, +10.05] | 6/7/0 | +19.54 | [+12.20, +27.31] |
| C3a | A1_topic_must - A0_topic | -3.50 | [-12.41, +2.33] | 3/6/4 | +18.60 | [+11.05, +26.65] |
| C3b | A2_topic_must_not - A0_topic | +5.94 | [+1.28, +11.72] | 6/1/6 | +0.16 | [-0.62, +0.96] |
| C3c | A3_topic_must_must_not - A0_topic | +4.01 | [-1.27, +10.05] | 6/7/0 | +19.54 | [+12.20, +27.31] |

