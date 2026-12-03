# Additional metrics and complexity strata (EXPLORATORY; not part of the frozen protocol)

Original-instruction ranking vs original qrels. x100, 95% paired bootstrap CI over pairs (10,000, seed 0).

## robust04

| System | nDCG@10 | Recall@10 | Recall@100 | MRR | p-MRR |
|---|---|---|---|---|---|
| B0_bm25_query | 19.6 [13.7, 26.1] | 8.5 [5.1, 12.6] | 30.0 [24.1, 36.3] | 40.0 [29.1, 51.3] | 0.0 [0.0, 0.0] |
| B2_bm25_query_plus_instruction | 24.6 [19.0, 30.7] | 12.3 [8.6, 16.7] | 37.9 [32.3, 43.7] | 52.0 [41.3, 63.3] | -3.1 [-9.3, 2.8] |
| A0_topic [P1+E2] | 24.2 [17.9, 31.1] | 11.1 [7.4, 15.6] | 34.0 [28.1, 40.2] | 50.1 [38.4, 61.8] | -1.4 [-7.1, 4.0] |
| A1_topic_must [P1+E2] | 33.8 [26.7, 41.3] | 14.6 [10.8, 18.9] | 42.1 [36.5, 47.7] | 56.6 [46.0, 67.4] | 0.2 [-6.5, 6.8] |
| A2_topic_must_not [P1+E2] | 24.2 [17.9, 31.1] | 11.1 [7.4, 15.6] | 34.0 [28.1, 40.2] | 50.1 [38.4, 61.8] | 0.6 [-5.0, 6.2] |
| A3_topic_must_must_not [P1+E2] | 33.9 [26.7, 41.4] | 14.6 [10.8, 18.9] | 41.9 [36.4, 47.5] | 56.6 [46.0, 67.4] | 2.0 [-5.1, 8.7] |
| A4_full [P1+E2] | 33.9 [26.7, 41.4] | 14.6 [10.8, 18.9] | 41.8 [36.3, 47.5] | 56.9 [46.3, 67.6] | 1.7 [-5.3, 8.4] |
| A0_topic [P1+E2 learned] | 24.2 [17.9, 31.1] | 11.1 [7.4, 15.6] | 34.0 [28.1, 40.2] | 50.1 [38.4, 61.8] | -1.4 [-7.1, 4.0] |
| A1_topic_must [P1+E2 learned] | 33.6 [26.5, 41.2] | 14.5 [10.7, 18.8] | 42.0 [36.5, 47.7] | 56.6 [46.0, 67.4] | 0.9 [-6.1, 7.5] |
| A2_topic_must_not [P1+E2 learned] | 24.2 [17.9, 31.1] | 11.1 [7.4, 15.6] | 34.0 [28.1, 40.2] | 50.1 [38.4, 61.8] | -1.7 [-7.4, 3.8] |
| A3_topic_must_must_not [P1+E2 learned] | 33.6 [26.5, 41.2] | 14.5 [10.7, 18.8] | 42.0 [36.5, 47.7] | 56.6 [46.0, 67.4] | 0.5 [-6.4, 7.2] |
| A4_full [P1+E2 learned] | 33.6 [26.5, 41.2] | 14.5 [10.7, 18.8] | 42.0 [36.5, 47.7] | 56.6 [46.0, 67.4] | 0.5 [-6.4, 7.2] |
| A0_topic [P0++E0] | 19.6 [13.7, 26.1] | 8.5 [5.1, 12.6] | 30.0 [24.1, 36.3] | 40.0 [29.1, 51.3] | 0.0 [0.0, 0.0] |
| A1_topic_must [P0++E0] | 22.2 [16.4, 28.4] | 8.9 [6.0, 12.6] | 31.2 [25.2, 37.5] | 45.2 [34.3, 56.1] | -0.0 [-2.1, 2.6] |
| A2_topic_must_not [P0++E0] | 12.7 [7.5, 18.4] | 6.0 [2.8, 10.0] | 22.6 [16.9, 28.7] | 27.4 [17.4, 38.1] | 3.3 [-2.0, 9.0] |
| A3_topic_must_must_not [P0++E0] | 15.3 [9.9, 21.3] | 6.7 [3.9, 10.2] | 25.3 [19.4, 31.5] | 30.8 [20.9, 41.4] | 3.4 [-2.4, 9.5] |
| A4_full [P0++E0] | 15.3 [9.9, 21.3] | 6.7 [3.9, 10.2] | 25.3 [19.4, 31.5] | 30.8 [20.9, 41.4] | 3.4 [-2.4, 9.5] |
| A0_topic [P0++E0 learned] | 19.6 [13.7, 26.1] | 8.5 [5.1, 12.6] | 30.0 [24.1, 36.3] | 40.0 [29.1, 51.3] | 0.0 [0.0, 0.0] |
| A1_topic_must [P0++E0 learned] | 21.2 [15.5, 27.4] | 8.7 [5.8, 12.4] | 31.3 [25.3, 37.6] | 44.2 [33.3, 55.3] | 0.6 [-0.7, 2.8] |
| A2_topic_must_not [P0++E0 learned] | 17.0 [11.4, 23.2] | 7.3 [4.1, 11.4] | 28.0 [22.4, 34.1] | 36.2 [25.7, 47.4] | 2.0 [-1.2, 5.5] |
| A3_topic_must_must_not [P0++E0 learned] | 18.3 [12.9, 24.3] | 7.5 [4.8, 11.1] | 29.8 [24.1, 35.9] | 38.5 [28.1, 49.4] | 2.6 [-1.0, 6.5] |
| A4_full [P0++E0 learned] | 18.3 [12.9, 24.3] | 7.5 [4.8, 11.1] | 29.8 [24.1, 35.9] | 38.5 [28.1, 49.4] | 2.6 [-1.0, 6.5] |
| B1_dense_query | 40.7 [33.2, 48.3] | 18.4 [13.3, 24.1] | 43.6 [36.6, 50.7] | 71.4 [60.6, 81.7] | 0.0 [0.0, 0.0] |
| B1b_dense_query_plus_instruction | 26.5 [19.5, 33.8] | 11.5 [8.1, 15.3] | 39.5 [32.5, 46.5] | 47.3 [36.6, 58.3] | -6.8 [-12.5, -1.7] |

## core17

| System | nDCG@10 | Recall@10 | Recall@100 | MRR | p-MRR |
|---|---|---|---|---|---|
| B0_bm25_query | 15.9 [6.3, 27.9] | 4.1 [1.5, 7.6] | 23.4 [14.4, 33.4] | 36.4 [20.1, 54.1] | 0.0 [0.0, 0.0] |
| B2_bm25_query_plus_instruction | 18.3 [10.1, 29.3] | 4.4 [2.4, 6.8] | 25.6 [20.1, 31.4] | 45.1 [29.3, 62.5] | -1.1 [-9.9, 6.5] |
| A0_topic [P1+E2] | 19.4 [10.2, 31.2] | 4.9 [2.3, 8.3] | 28.2 [20.3, 37.1] | 49.5 [33.0, 66.9] | -1.6 [-10.0, 6.5] |
| A1_topic_must [P1+E2] | 34.7 [21.8, 48.8] | 10.5 [5.4, 16.5] | 31.6 [25.7, 37.7] | 71.6 [55.1, 87.3] | 1.4 [-4.2, 7.2] |
| A2_topic_must_not [P1+E2] | 19.4 [10.2, 31.2] | 4.9 [2.3, 8.3] | 27.5 [19.6, 36.6] | 49.5 [32.9, 66.9] | 1.0 [-12.5, 15.4] |
| A3_topic_must_must_not [P1+E2] | 33.6 [20.6, 47.8] | 10.4 [5.3, 16.5] | 31.1 [24.8, 37.4] | 66.7 [49.3, 83.4] | 5.3 [-6.2, 18.0] |
| A4_full [P1+E2] | 33.6 [20.6, 47.8] | 10.4 [5.3, 16.5] | 31.1 [24.8, 37.4] | 66.7 [49.3, 83.4] | 5.3 [-6.2, 18.0] |
| A0_topic [P1+E2 learned] | 19.4 [10.2, 31.2] | 4.9 [2.3, 8.3] | 28.2 [20.3, 37.1] | 49.5 [33.0, 66.9] | -1.6 [-10.0, 6.5] |
| A1_topic_must [P1+E2 learned] | 33.9 [21.6, 47.6] | 9.8 [5.3, 15.1] | 31.6 [25.7, 37.8] | 71.6 [55.1, 87.3] | 0.5 [-4.8, 6.1] |
| A2_topic_must_not [P1+E2 learned] | 19.4 [10.2, 31.2] | 4.9 [2.3, 8.3] | 28.4 [20.6, 37.4] | 49.6 [33.1, 66.9] | -2.1 [-10.6, 6.1] |
| A3_topic_must_must_not [P1+E2 learned] | 33.9 [21.6, 47.6] | 9.8 [5.3, 15.1] | 31.8 [25.9, 37.9] | 71.6 [55.1, 87.3] | 0.6 [-4.6, 6.1] |
| A4_full [P1+E2 learned] | 33.9 [21.6, 47.6] | 9.8 [5.3, 15.1] | 31.8 [25.9, 37.9] | 71.6 [55.1, 87.3] | 0.6 [-4.6, 6.1] |
| A0_topic [P0++E0] | 15.9 [6.3, 27.9] | 4.1 [1.5, 7.6] | 23.4 [14.4, 33.4] | 36.4 [20.1, 54.1] | 0.0 [0.0, 0.0] |
| A1_topic_must [P0++E0] | 14.5 [5.0, 26.8] | 3.5 [1.2, 6.4] | 24.1 [15.3, 34.1] | 34.2 [17.8, 52.2] | 0.7 [-0.6, 2.2] |
| A2_topic_must_not [P0++E0] | 11.0 [4.4, 19.3] | 3.2 [0.9, 6.5] | 18.4 [10.8, 28.1] | 29.7 [14.6, 47.0] | 16.7 [7.7, 27.5] |
| A3_topic_must_must_not [P0++E0] | 12.8 [3.6, 24.6] | 3.2 [0.9, 6.1] | 20.6 [12.7, 30.4] | 27.4 [12.3, 44.8] | 18.3 [7.9, 30.7] |
| A4_full [P0++E0] | 12.8 [3.6, 24.6] | 3.2 [0.9, 6.1] | 20.6 [12.7, 30.4] | 27.4 [12.3, 44.8] | 18.3 [7.9, 30.7] |
| A0_topic [P0++E0 learned] | 15.9 [6.3, 27.9] | 4.1 [1.5, 7.6] | 23.4 [14.4, 33.4] | 36.4 [20.1, 54.1] | 0.0 [0.0, 0.0] |
| A1_topic_must [P0++E0 learned] | 15.2 [5.4, 27.5] | 3.9 [1.2, 7.4] | 23.9 [15.1, 34.0] | 34.9 [18.4, 52.9] | 0.2 [-0.9, 1.4] |
| A2_topic_must_not [P0++E0 learned] | 14.8 [5.3, 26.7] | 3.9 [1.2, 7.4] | 20.4 [12.4, 30.2] | 32.1 [17.1, 48.8] | 8.7 [3.3, 15.5] |
| A3_topic_must_must_not [P0++E0 learned] | 14.1 [4.5, 26.2] | 3.6 [0.9, 7.2] | 21.2 [13.1, 30.9] | 30.3 [15.2, 47.2] | 9.3 [3.5, 16.6] |
| A4_full [P0++E0 learned] | 14.1 [4.5, 26.2] | 3.6 [0.9, 7.2] | 21.2 [13.1, 30.9] | 30.3 [15.2, 47.2] | 9.3 [3.5, 16.6] |
| B1_dense_query | 38.0 [24.0, 52.8] | 9.6 [5.3, 15.4] | 35.2 [24.8, 46.5] | 59.3 [41.1, 77.1] | 0.0 [0.0, 0.0] |
| B1b_dense_query_plus_instruction | 36.1 [23.5, 49.9] | 9.8 [5.4, 16.1] | 34.8 [26.3, 44.0] | 61.9 [45.9, 77.5] | -2.9 [-9.1, 3.5] |

## news21

| System | nDCG@10 | Recall@10 | Recall@100 | MRR | p-MRR |
|---|---|---|---|---|---|
| B0_bm25_query | 25.1 [17.7, 33.1] | 12.6 [8.3, 17.8] | 40.0 [31.1, 49.6] | 50.2 [37.9, 63.2] | 0.0 [0.0, 0.0] |
| B2_bm25_query_plus_instruction | 34.7 [27.3, 42.2] | 17.7 [12.6, 23.7] | 58.0 [50.5, 65.5] | 67.9 [55.0, 79.9] | -2.1 [-5.8, 1.5] |
| A0_topic [P1+E2] | 27.6 [19.3, 36.1] | 14.2 [9.2, 19.8] | 45.6 [36.0, 55.4] | 56.4 [43.0, 69.9] | -5.4 [-12.0, 0.7] |
| A1_topic_must [P1+E2] | 41.4 [32.8, 50.2] | 18.5 [13.8, 23.5] | 55.9 [48.4, 63.6] | 75.4 [63.2, 86.4] | -4.4 [-11.1, 1.9] |
| A2_topic_must_not [P1+E2] | 27.4 [19.2, 35.7] | 13.9 [8.9, 19.5] | 43.7 [34.2, 53.7] | 55.8 [42.3, 69.5] | -4.2 [-12.1, 3.3] |
| A3_topic_must_must_not [P1+E2] | 41.6 [32.9, 50.5] | 18.4 [13.7, 23.4] | 54.4 [46.5, 62.4] | 74.8 [62.2, 86.2] | -2.7 [-9.8, 4.0] |
| A4_full [P1+E2] | 41.6 [32.9, 50.5] | 18.4 [13.7, 23.4] | 54.4 [46.5, 62.4] | 74.8 [62.2, 86.2] | -2.7 [-9.8, 4.0] |
| A0_topic [P1+E2 learned] | 27.6 [19.3, 36.1] | 14.2 [9.2, 19.8] | 45.6 [36.0, 55.4] | 56.4 [43.0, 69.9] | -5.4 [-12.0, 0.7] |
| A1_topic_must [P1+E2 learned] | 41.4 [32.6, 50.5] | 18.6 [13.7, 23.8] | 55.8 [48.3, 63.5] | 75.2 [63.0, 86.4] | -4.7 [-11.6, 1.7] |
| A2_topic_must_not [P1+E2 learned] | 27.6 [19.3, 36.1] | 14.2 [9.2, 19.8] | 45.6 [36.0, 55.4] | 56.4 [43.0, 69.9] | -5.0 [-11.5, 1.1] |
| A3_topic_must_must_not [P1+E2 learned] | 41.4 [32.6, 50.5] | 18.6 [13.7, 23.8] | 55.8 [48.3, 63.5] | 75.2 [63.0, 86.4] | -4.6 [-11.4, 1.8] |
| A4_full [P1+E2 learned] | 41.4 [32.6, 50.5] | 18.6 [13.7, 23.8] | 55.8 [48.3, 63.5] | 75.2 [63.0, 86.4] | -4.6 [-11.4, 1.8] |
| A0_topic [P0++E0] | 25.1 [17.7, 33.1] | 12.6 [8.3, 17.8] | 40.0 [31.1, 49.6] | 50.2 [37.9, 63.2] | 0.0 [0.0, 0.0] |
| A1_topic_must [P0++E0] | 25.1 [17.7, 33.1] | 12.8 [8.4, 17.9] | 40.3 [31.1, 50.0] | 50.2 [37.9, 63.2] | 0.0 [-7.4, 7.4] |
| A2_topic_must_not [P0++E0] | 20.9 [13.8, 28.3] | 10.4 [6.2, 15.4] | 31.0 [22.2, 40.7] | 44.8 [32.0, 58.0] | 16.7 [5.9, 28.6] |
| A3_topic_must_must_not [P0++E0] | 20.9 [13.9, 28.4] | 10.5 [6.3, 15.6] | 31.3 [22.4, 41.0] | 44.8 [32.0, 58.0] | 15.5 [1.7, 29.2] |
| A4_full [P0++E0] | 20.9 [13.9, 28.4] | 10.5 [6.3, 15.6] | 31.3 [22.4, 41.0] | 44.8 [32.0, 58.0] | 15.5 [1.7, 29.2] |
| A0_topic [P0++E0 learned] | 25.1 [17.7, 33.1] | 12.6 [8.3, 17.8] | 40.0 [31.1, 49.6] | 50.2 [37.9, 63.2] | 0.0 [0.0, 0.0] |
| A1_topic_must [P0++E0 learned] | 25.1 [17.7, 33.1] | 12.8 [8.4, 17.9] | 40.2 [31.1, 49.8] | 50.2 [37.9, 63.2] | -1.2 [-6.1, 3.3] |
| A2_topic_must_not [P0++E0 learned] | 24.6 [17.2, 32.6] | 12.0 [7.8, 17.0] | 37.6 [28.9, 46.8] | 51.7 [38.5, 65.0] | 9.2 [3.3, 15.7] |
| A3_topic_must_must_not [P0++E0 learned] | 24.6 [17.3, 32.6] | 12.1 [7.9, 17.2] | 37.7 [29.0, 47.1] | 51.7 [38.5, 65.0] | 7.6 [-0.1, 15.4] |
| A4_full [P0++E0 learned] | 24.6 [17.3, 32.6] | 12.1 [7.9, 17.2] | 37.7 [29.0, 47.1] | 51.7 [38.5, 65.0] | 7.6 [-0.1, 15.4] |
| B1_dense_query | 41.3 [32.1, 50.6] | 19.5 [14.3, 25.0] | 56.1 [46.5, 65.2] | 72.0 [59.5, 83.5] | 0.0 [0.0, 0.0] |
| B1b_dense_query_plus_instruction | 43.1 [35.1, 51.4] | 21.1 [15.7, 27.1] | 59.2 [51.9, 66.7] | 79.4 [68.1, 89.9] | -2.1 [-5.3, 1.1] |

## Complexity strata: mean p-MRR x100 (n pairs)

| Task | System | Stratum | n | p-MRR |
|---|---|---|---:|---:|
| robust04 | B0_bm25_query | edit has negation | 15 | +0.0 |
| robust04 | B0_bm25_query | edit has no negation | 37 | +0.0 |
| robust04 | B0_bm25_query | adds >=1 MUST_NOT (P0+ count) | 22 | +0.0 |
| robust04 | B0_bm25_query | adds no MUST_NOT | 30 | +0.0 |
| robust04 | B0_bm25_query | <=2 constraints | 35 | +0.0 |
| robust04 | B0_bm25_query | 3-4 constraints | 11 | +0.0 |
| robust04 | B0_bm25_query | >=5 constraints | 6 | +0.0 |
| robust04 | B2_bm25_query_plus_instruction | edit has negation | 15 | -6.6 |
| robust04 | B2_bm25_query_plus_instruction | edit has no negation | 37 | -1.7 |
| robust04 | B2_bm25_query_plus_instruction | adds >=1 MUST_NOT (P0+ count) | 22 | -3.7 |
| robust04 | B2_bm25_query_plus_instruction | adds no MUST_NOT | 30 | -2.7 |
| robust04 | B2_bm25_query_plus_instruction | <=2 constraints | 35 | -3.3 |
| robust04 | B2_bm25_query_plus_instruction | 3-4 constraints | 11 | +1.5 |
| robust04 | B2_bm25_query_plus_instruction | >=5 constraints | 6 | -10.2 |
| robust04 | A0_topic [P1+E2] | edit has negation | 15 | -4.3 |
| robust04 | A0_topic [P1+E2] | edit has no negation | 37 | -0.3 |
| robust04 | A0_topic [P1+E2] | adds >=1 MUST_NOT (P0+ count) | 22 | -5.3 |
| robust04 | A0_topic [P1+E2] | adds no MUST_NOT | 30 | +1.4 |
| robust04 | A0_topic [P1+E2] | <=2 constraints | 35 | -3.2 |
| robust04 | A0_topic [P1+E2] | 3-4 constraints | 11 | +5.3 |
| robust04 | A0_topic [P1+E2] | >=5 constraints | 6 | -3.2 |
| robust04 | A1_topic_must [P1+E2] | edit has negation | 15 | +1.8 |
| robust04 | A1_topic_must [P1+E2] | edit has no negation | 37 | -0.4 |
| robust04 | A1_topic_must [P1+E2] | adds >=1 MUST_NOT (P0+ count) | 22 | -6.9 |
| robust04 | A1_topic_must [P1+E2] | adds no MUST_NOT | 30 | +5.5 |
| robust04 | A1_topic_must [P1+E2] | <=2 constraints | 35 | +1.8 |
| robust04 | A1_topic_must [P1+E2] | 3-4 constraints | 11 | +7.3 |
| robust04 | A1_topic_must [P1+E2] | >=5 constraints | 6 | -22.1 |
| robust04 | A2_topic_must_not [P1+E2] | edit has negation | 15 | -5.4 |
| robust04 | A2_topic_must_not [P1+E2] | edit has no negation | 37 | +3.0 |
| robust04 | A2_topic_must_not [P1+E2] | adds >=1 MUST_NOT (P0+ count) | 22 | -0.8 |
| robust04 | A2_topic_must_not [P1+E2] | adds no MUST_NOT | 30 | +1.6 |
| robust04 | A2_topic_must_not [P1+E2] | <=2 constraints | 35 | -0.2 |
| robust04 | A2_topic_must_not [P1+E2] | 3-4 constraints | 11 | +5.9 |
| robust04 | A2_topic_must_not [P1+E2] | >=5 constraints | 6 | -4.6 |
| robust04 | A3_topic_must_must_not [P1+E2] | edit has negation | 15 | +2.9 |
| robust04 | A3_topic_must_must_not [P1+E2] | edit has no negation | 37 | +1.6 |
| robust04 | A3_topic_must_must_not [P1+E2] | adds >=1 MUST_NOT (P0+ count) | 22 | -3.9 |
| robust04 | A3_topic_must_must_not [P1+E2] | adds no MUST_NOT | 30 | +6.3 |
| robust04 | A3_topic_must_must_not [P1+E2] | <=2 constraints | 35 | +4.3 |
| robust04 | A3_topic_must_must_not [P1+E2] | 3-4 constraints | 11 | +7.9 |
| robust04 | A3_topic_must_must_not [P1+E2] | >=5 constraints | 6 | -22.7 |
| robust04 | A4_full [P1+E2] | edit has negation | 15 | +2.9 |
| robust04 | A4_full [P1+E2] | edit has no negation | 37 | +1.2 |
| robust04 | A4_full [P1+E2] | adds >=1 MUST_NOT (P0+ count) | 22 | -3.9 |
| robust04 | A4_full [P1+E2] | adds no MUST_NOT | 30 | +5.9 |
| robust04 | A4_full [P1+E2] | <=2 constraints | 35 | +4.0 |
| robust04 | A4_full [P1+E2] | 3-4 constraints | 11 | +7.9 |
| robust04 | A4_full [P1+E2] | >=5 constraints | 6 | -22.7 |
| robust04 | A0_topic [P1+E2 learned] | edit has negation | 15 | -4.3 |
| robust04 | A0_topic [P1+E2 learned] | edit has no negation | 37 | -0.3 |
| robust04 | A0_topic [P1+E2 learned] | adds >=1 MUST_NOT (P0+ count) | 22 | -5.3 |
| robust04 | A0_topic [P1+E2 learned] | adds no MUST_NOT | 30 | +1.4 |
| robust04 | A0_topic [P1+E2 learned] | <=2 constraints | 35 | -3.2 |
| robust04 | A0_topic [P1+E2 learned] | 3-4 constraints | 11 | +5.3 |
| robust04 | A0_topic [P1+E2 learned] | >=5 constraints | 6 | -3.2 |
| robust04 | A1_topic_must [P1+E2 learned] | edit has negation | 15 | +2.0 |
| robust04 | A1_topic_must [P1+E2 learned] | edit has no negation | 37 | +0.4 |
| robust04 | A1_topic_must [P1+E2 learned] | adds >=1 MUST_NOT (P0+ count) | 22 | -6.6 |
| robust04 | A1_topic_must [P1+E2 learned] | adds no MUST_NOT | 30 | +6.3 |
| robust04 | A1_topic_must [P1+E2 learned] | <=2 constraints | 35 | +2.5 |
| robust04 | A1_topic_must [P1+E2 learned] | 3-4 constraints | 11 | +8.2 |
| robust04 | A1_topic_must [P1+E2 learned] | >=5 constraints | 6 | -22.1 |
| robust04 | A2_topic_must_not [P1+E2 learned] | edit has negation | 15 | -3.9 |
| robust04 | A2_topic_must_not [P1+E2 learned] | edit has no negation | 37 | -0.7 |
| robust04 | A2_topic_must_not [P1+E2 learned] | adds >=1 MUST_NOT (P0+ count) | 22 | -5.5 |
| robust04 | A2_topic_must_not [P1+E2 learned] | adds no MUST_NOT | 30 | +1.1 |
| robust04 | A2_topic_must_not [P1+E2 learned] | <=2 constraints | 35 | -3.6 |
| robust04 | A2_topic_must_not [P1+E2 learned] | 3-4 constraints | 11 | +5.2 |
| robust04 | A2_topic_must_not [P1+E2 learned] | >=5 constraints | 6 | -3.1 |
| robust04 | A3_topic_must_must_not [P1+E2 learned] | edit has negation | 15 | +1.9 |
| robust04 | A3_topic_must_must_not [P1+E2 learned] | edit has no negation | 37 | -0.1 |
| robust04 | A3_topic_must_must_not [P1+E2 learned] | adds >=1 MUST_NOT (P0+ count) | 22 | -7.0 |
| robust04 | A3_topic_must_must_not [P1+E2 learned] | adds no MUST_NOT | 30 | +6.0 |
| robust04 | A3_topic_must_must_not [P1+E2 learned] | <=2 constraints | 35 | +2.0 |
| robust04 | A3_topic_must_must_not [P1+E2 learned] | 3-4 constraints | 11 | +8.0 |
| robust04 | A3_topic_must_must_not [P1+E2 learned] | >=5 constraints | 6 | -22.1 |
| robust04 | A4_full [P1+E2 learned] | edit has negation | 15 | +1.9 |
| robust04 | A4_full [P1+E2 learned] | edit has no negation | 37 | -0.1 |
| robust04 | A4_full [P1+E2 learned] | adds >=1 MUST_NOT (P0+ count) | 22 | -7.0 |
| robust04 | A4_full [P1+E2 learned] | adds no MUST_NOT | 30 | +6.0 |
| robust04 | A4_full [P1+E2 learned] | <=2 constraints | 35 | +2.0 |
| robust04 | A4_full [P1+E2 learned] | 3-4 constraints | 11 | +8.0 |
| robust04 | A4_full [P1+E2 learned] | >=5 constraints | 6 | -22.1 |
| robust04 | A0_topic [P0++E0] | edit has negation | 15 | +0.0 |
| robust04 | A0_topic [P0++E0] | edit has no negation | 37 | +0.0 |
| robust04 | A0_topic [P0++E0] | adds >=1 MUST_NOT (P0+ count) | 22 | +0.0 |
| robust04 | A0_topic [P0++E0] | adds no MUST_NOT | 30 | +0.0 |
| robust04 | A0_topic [P0++E0] | <=2 constraints | 35 | +0.0 |
| robust04 | A0_topic [P0++E0] | 3-4 constraints | 11 | +0.0 |
| robust04 | A0_topic [P0++E0] | >=5 constraints | 6 | +0.0 |
| robust04 | A1_topic_must [P0++E0] | edit has negation | 15 | -0.1 |
| robust04 | A1_topic_must [P0++E0] | edit has no negation | 37 | +0.0 |
| robust04 | A1_topic_must [P0++E0] | adds >=1 MUST_NOT (P0+ count) | 22 | +2.3 |
| robust04 | A1_topic_must [P0++E0] | adds no MUST_NOT | 30 | -1.7 |
| robust04 | A1_topic_must [P0++E0] | <=2 constraints | 35 | -1.3 |
| robust04 | A1_topic_must [P0++E0] | 3-4 constraints | 11 | -0.6 |
| robust04 | A1_topic_must [P0++E0] | >=5 constraints | 6 | +8.5 |
| robust04 | A2_topic_must_not [P0++E0] | edit has negation | 15 | +14.1 |
| robust04 | A2_topic_must_not [P0++E0] | edit has no negation | 37 | -1.0 |
| robust04 | A2_topic_must_not [P0++E0] | adds >=1 MUST_NOT (P0+ count) | 22 | +8.0 |
| robust04 | A2_topic_must_not [P0++E0] | adds no MUST_NOT | 30 | -0.1 |
| robust04 | A2_topic_must_not [P0++E0] | <=2 constraints | 35 | +4.7 |
| robust04 | A2_topic_must_not [P0++E0] | 3-4 constraints | 11 | -4.8 |
| robust04 | A2_topic_must_not [P0++E0] | >=5 constraints | 6 | +10.2 |
| robust04 | A3_topic_must_must_not [P0++E0] | edit has negation | 15 | +13.7 |
| robust04 | A3_topic_must_must_not [P0++E0] | edit has no negation | 37 | -0.8 |
| robust04 | A3_topic_must_must_not [P0++E0] | adds >=1 MUST_NOT (P0+ count) | 22 | +10.3 |
| robust04 | A3_topic_must_must_not [P0++E0] | adds no MUST_NOT | 30 | -1.7 |
| robust04 | A3_topic_must_must_not [P0++E0] | <=2 constraints | 35 | +3.4 |
| robust04 | A3_topic_must_must_not [P0++E0] | 3-4 constraints | 11 | -5.0 |
| robust04 | A3_topic_must_must_not [P0++E0] | >=5 constraints | 6 | +18.4 |
| robust04 | A4_full [P0++E0] | edit has negation | 15 | +13.7 |
| robust04 | A4_full [P0++E0] | edit has no negation | 37 | -0.8 |
| robust04 | A4_full [P0++E0] | adds >=1 MUST_NOT (P0+ count) | 22 | +10.3 |
| robust04 | A4_full [P0++E0] | adds no MUST_NOT | 30 | -1.7 |
| robust04 | A4_full [P0++E0] | <=2 constraints | 35 | +3.4 |
| robust04 | A4_full [P0++E0] | 3-4 constraints | 11 | -5.0 |
| robust04 | A4_full [P0++E0] | >=5 constraints | 6 | +18.4 |
| robust04 | A0_topic [P0++E0 learned] | edit has negation | 15 | +0.0 |
| robust04 | A0_topic [P0++E0 learned] | edit has no negation | 37 | +0.0 |
| robust04 | A0_topic [P0++E0 learned] | adds >=1 MUST_NOT (P0+ count) | 22 | +0.0 |
| robust04 | A0_topic [P0++E0 learned] | adds no MUST_NOT | 30 | +0.0 |
| robust04 | A0_topic [P0++E0 learned] | <=2 constraints | 35 | +0.0 |
| robust04 | A0_topic [P0++E0 learned] | 3-4 constraints | 11 | +0.0 |
| robust04 | A0_topic [P0++E0 learned] | >=5 constraints | 6 | +0.0 |
| robust04 | A1_topic_must [P0++E0 learned] | edit has negation | 15 | +0.0 |
| robust04 | A1_topic_must [P0++E0 learned] | edit has no negation | 37 | +0.9 |
| robust04 | A1_topic_must [P0++E0 learned] | adds >=1 MUST_NOT (P0+ count) | 22 | +2.1 |
| robust04 | A1_topic_must [P0++E0 learned] | adds no MUST_NOT | 30 | -0.4 |
| robust04 | A1_topic_must [P0++E0 learned] | <=2 constraints | 35 | -0.4 |
| robust04 | A1_topic_must [P0++E0 learned] | 3-4 constraints | 11 | -0.0 |
| robust04 | A1_topic_must [P0++E0 learned] | >=5 constraints | 6 | +7.8 |
| robust04 | A2_topic_must_not [P0++E0 learned] | edit has negation | 15 | +9.7 |
| robust04 | A2_topic_must_not [P0++E0 learned] | edit has no negation | 37 | -1.1 |
| robust04 | A2_topic_must_not [P0++E0 learned] | adds >=1 MUST_NOT (P0+ count) | 22 | +4.9 |
| robust04 | A2_topic_must_not [P0++E0 learned] | adds no MUST_NOT | 30 | -0.2 |
| robust04 | A2_topic_must_not [P0++E0 learned] | <=2 constraints | 35 | +3.1 |
| robust04 | A2_topic_must_not [P0++E0 learned] | 3-4 constraints | 11 | -2.6 |
| robust04 | A2_topic_must_not [P0++E0 learned] | >=5 constraints | 6 | +3.9 |
| robust04 | A3_topic_must_must_not [P0++E0 learned] | edit has negation | 15 | +9.9 |
| robust04 | A3_topic_must_must_not [P0++E0 learned] | edit has no negation | 37 | -0.4 |
| robust04 | A3_topic_must_must_not [P0++E0 learned] | adds >=1 MUST_NOT (P0+ count) | 22 | +7.0 |
| robust04 | A3_topic_must_must_not [P0++E0 learned] | adds no MUST_NOT | 30 | -0.6 |
| robust04 | A3_topic_must_must_not [P0++E0 learned] | <=2 constraints | 35 | +2.7 |
| robust04 | A3_topic_must_must_not [P0++E0 learned] | 3-4 constraints | 11 | -2.6 |
| robust04 | A3_topic_must_must_not [P0++E0 learned] | >=5 constraints | 6 | +11.3 |
| robust04 | A4_full [P0++E0 learned] | edit has negation | 15 | +9.9 |
| robust04 | A4_full [P0++E0 learned] | edit has no negation | 37 | -0.4 |
| robust04 | A4_full [P0++E0 learned] | adds >=1 MUST_NOT (P0+ count) | 22 | +7.0 |
| robust04 | A4_full [P0++E0 learned] | adds no MUST_NOT | 30 | -0.6 |
| robust04 | A4_full [P0++E0 learned] | <=2 constraints | 35 | +2.7 |
| robust04 | A4_full [P0++E0 learned] | 3-4 constraints | 11 | -2.6 |
| robust04 | A4_full [P0++E0 learned] | >=5 constraints | 6 | +11.3 |
| robust04 | B1_dense_query | edit has negation | 15 | +0.0 |
| robust04 | B1_dense_query | edit has no negation | 37 | +0.0 |
| robust04 | B1_dense_query | adds >=1 MUST_NOT (P0+ count) | 22 | +0.0 |
| robust04 | B1_dense_query | adds no MUST_NOT | 30 | +0.0 |
| robust04 | B1_dense_query | <=2 constraints | 35 | +0.0 |
| robust04 | B1_dense_query | 3-4 constraints | 11 | +0.0 |
| robust04 | B1_dense_query | >=5 constraints | 6 | +0.0 |
| robust04 | B1b_dense_query_plus_instruction | edit has negation | 15 | -6.0 |
| robust04 | B1b_dense_query_plus_instruction | edit has no negation | 37 | -7.1 |
| robust04 | B1b_dense_query_plus_instruction | adds >=1 MUST_NOT (P0+ count) | 22 | -10.0 |
| robust04 | B1b_dense_query_plus_instruction | adds no MUST_NOT | 30 | -4.4 |
| robust04 | B1b_dense_query_plus_instruction | <=2 constraints | 35 | -7.5 |
| robust04 | B1b_dense_query_plus_instruction | 3-4 constraints | 11 | -2.5 |
| robust04 | B1b_dense_query_plus_instruction | >=5 constraints | 6 | -10.3 |
| core17 | B0_bm25_query | edit has negation | 8 | +0.0 |
| core17 | B0_bm25_query | edit has no negation | 12 | +0.0 |
| core17 | B0_bm25_query | adds >=1 MUST_NOT (P0+ count) | 10 | +0.0 |
| core17 | B0_bm25_query | adds no MUST_NOT | 10 | +0.0 |
| core17 | B0_bm25_query | <=2 constraints | 15 | +0.0 |
| core17 | B0_bm25_query | 3-4 constraints | 3 | +0.0 |
| core17 | B0_bm25_query | >=5 constraints | 2 | +0.0 |
| core17 | B2_bm25_query_plus_instruction | edit has negation | 8 | -9.1 |
| core17 | B2_bm25_query_plus_instruction | edit has no negation | 12 | +4.3 |
| core17 | B2_bm25_query_plus_instruction | adds >=1 MUST_NOT (P0+ count) | 10 | -13.1 |
| core17 | B2_bm25_query_plus_instruction | adds no MUST_NOT | 10 | +11.0 |
| core17 | B2_bm25_query_plus_instruction | <=2 constraints | 15 | -0.5 |
| core17 | B2_bm25_query_plus_instruction | 3-4 constraints | 3 | +2.6 |
| core17 | B2_bm25_query_plus_instruction | >=5 constraints | 2 | -11.0 |
| core17 | A0_topic [P1+E2] | edit has negation | 8 | -2.4 |
| core17 | A0_topic [P1+E2] | edit has no negation | 12 | -1.1 |
| core17 | A0_topic [P1+E2] | adds >=1 MUST_NOT (P0+ count) | 10 | -11.7 |
| core17 | A0_topic [P1+E2] | adds no MUST_NOT | 10 | +8.5 |
| core17 | A0_topic [P1+E2] | <=2 constraints | 15 | +0.8 |
| core17 | A0_topic [P1+E2] | 3-4 constraints | 3 | -7.3 |
| core17 | A0_topic [P1+E2] | >=5 constraints | 2 | -11.0 |
| core17 | A1_topic_must [P1+E2] | edit has negation | 8 | +2.7 |
| core17 | A1_topic_must [P1+E2] | edit has no negation | 12 | +0.5 |
| core17 | A1_topic_must [P1+E2] | adds >=1 MUST_NOT (P0+ count) | 10 | -5.6 |
| core17 | A1_topic_must [P1+E2] | adds no MUST_NOT | 10 | +8.3 |
| core17 | A1_topic_must [P1+E2] | <=2 constraints | 15 | +3.0 |
| core17 | A1_topic_must [P1+E2] | 3-4 constraints | 3 | +1.6 |
| core17 | A1_topic_must [P1+E2] | >=5 constraints | 2 | -11.0 |
| core17 | A2_topic_must_not [P1+E2] | edit has negation | 8 | +7.9 |
| core17 | A2_topic_must_not [P1+E2] | edit has no negation | 12 | -3.6 |
| core17 | A2_topic_must_not [P1+E2] | adds >=1 MUST_NOT (P0+ count) | 10 | -6.6 |
| core17 | A2_topic_must_not [P1+E2] | adds no MUST_NOT | 10 | +8.6 |
| core17 | A2_topic_must_not [P1+E2] | <=2 constraints | 15 | +9.3 |
| core17 | A2_topic_must_not [P1+E2] | 3-4 constraints | 3 | -33.0 |
| core17 | A2_topic_must_not [P1+E2] | >=5 constraints | 2 | -11.0 |
| core17 | A3_topic_must_must_not [P1+E2] | edit has negation | 8 | +11.6 |
| core17 | A3_topic_must_must_not [P1+E2] | edit has no negation | 12 | +1.2 |
| core17 | A3_topic_must_must_not [P1+E2] | adds >=1 MUST_NOT (P0+ count) | 10 | +2.0 |
| core17 | A3_topic_must_must_not [P1+E2] | adds no MUST_NOT | 10 | +8.7 |
| core17 | A3_topic_must_must_not [P1+E2] | <=2 constraints | 15 | +11.4 |
| core17 | A3_topic_must_must_not [P1+E2] | 3-4 constraints | 3 | -13.8 |
| core17 | A3_topic_must_must_not [P1+E2] | >=5 constraints | 2 | -11.0 |
| core17 | A4_full [P1+E2] | edit has negation | 8 | +11.6 |
| core17 | A4_full [P1+E2] | edit has no negation | 12 | +1.2 |
| core17 | A4_full [P1+E2] | adds >=1 MUST_NOT (P0+ count) | 10 | +2.0 |
| core17 | A4_full [P1+E2] | adds no MUST_NOT | 10 | +8.7 |
| core17 | A4_full [P1+E2] | <=2 constraints | 15 | +11.4 |
| core17 | A4_full [P1+E2] | 3-4 constraints | 3 | -13.8 |
| core17 | A4_full [P1+E2] | >=5 constraints | 2 | -11.0 |
| core17 | A0_topic [P1+E2 learned] | edit has negation | 8 | -2.4 |
| core17 | A0_topic [P1+E2 learned] | edit has no negation | 12 | -1.1 |
| core17 | A0_topic [P1+E2 learned] | adds >=1 MUST_NOT (P0+ count) | 10 | -11.7 |
| core17 | A0_topic [P1+E2 learned] | adds no MUST_NOT | 10 | +8.5 |
| core17 | A0_topic [P1+E2 learned] | <=2 constraints | 15 | +0.8 |
| core17 | A0_topic [P1+E2 learned] | 3-4 constraints | 3 | -7.3 |
| core17 | A0_topic [P1+E2 learned] | >=5 constraints | 2 | -11.0 |
| core17 | A1_topic_must [P1+E2 learned] | edit has negation | 8 | +0.7 |
| core17 | A1_topic_must [P1+E2 learned] | edit has no negation | 12 | +0.4 |
| core17 | A1_topic_must [P1+E2 learned] | adds >=1 MUST_NOT (P0+ count) | 10 | -7.2 |
| core17 | A1_topic_must [P1+E2 learned] | adds no MUST_NOT | 10 | +8.3 |
| core17 | A1_topic_must [P1+E2 learned] | <=2 constraints | 15 | +1.9 |
| core17 | A1_topic_must [P1+E2 learned] | 3-4 constraints | 3 | +1.1 |
| core17 | A1_topic_must [P1+E2 learned] | >=5 constraints | 2 | -11.0 |
| core17 | A2_topic_must_not [P1+E2 learned] | edit has negation | 8 | -4.4 |
| core17 | A2_topic_must_not [P1+E2 learned] | edit has no negation | 12 | -0.5 |
| core17 | A2_topic_must_not [P1+E2 learned] | adds >=1 MUST_NOT (P0+ count) | 10 | -12.7 |
| core17 | A2_topic_must_not [P1+E2 learned] | adds no MUST_NOT | 10 | +8.5 |
| core17 | A2_topic_must_not [P1+E2 learned] | <=2 constraints | 15 | -0.4 |
| core17 | A2_topic_must_not [P1+E2 learned] | 3-4 constraints | 3 | -4.7 |
| core17 | A2_topic_must_not [P1+E2 learned] | >=5 constraints | 2 | -11.0 |
| core17 | A3_topic_must_must_not [P1+E2 learned] | edit has negation | 8 | +0.5 |
| core17 | A3_topic_must_must_not [P1+E2 learned] | edit has no negation | 12 | +0.7 |
| core17 | A3_topic_must_must_not [P1+E2 learned] | adds >=1 MUST_NOT (P0+ count) | 10 | -7.1 |
| core17 | A3_topic_must_must_not [P1+E2 learned] | adds no MUST_NOT | 10 | +8.2 |
| core17 | A3_topic_must_must_not [P1+E2 learned] | <=2 constraints | 15 | +1.8 |
| core17 | A3_topic_must_must_not [P1+E2 learned] | 3-4 constraints | 3 | +2.4 |
| core17 | A3_topic_must_must_not [P1+E2 learned] | >=5 constraints | 2 | -11.0 |
| core17 | A4_full [P1+E2 learned] | edit has negation | 8 | +0.5 |
| core17 | A4_full [P1+E2 learned] | edit has no negation | 12 | +0.7 |
| core17 | A4_full [P1+E2 learned] | adds >=1 MUST_NOT (P0+ count) | 10 | -7.1 |
| core17 | A4_full [P1+E2 learned] | adds no MUST_NOT | 10 | +8.2 |
| core17 | A4_full [P1+E2 learned] | <=2 constraints | 15 | +1.8 |
| core17 | A4_full [P1+E2 learned] | 3-4 constraints | 3 | +2.4 |
| core17 | A4_full [P1+E2 learned] | >=5 constraints | 2 | -11.0 |
| core17 | A0_topic [P0++E0] | edit has negation | 8 | +0.0 |
| core17 | A0_topic [P0++E0] | edit has no negation | 12 | +0.0 |
| core17 | A0_topic [P0++E0] | adds >=1 MUST_NOT (P0+ count) | 10 | +0.0 |
| core17 | A0_topic [P0++E0] | adds no MUST_NOT | 10 | +0.0 |
| core17 | A0_topic [P0++E0] | <=2 constraints | 15 | +0.0 |
| core17 | A0_topic [P0++E0] | 3-4 constraints | 3 | +0.0 |
| core17 | A0_topic [P0++E0] | >=5 constraints | 2 | +0.0 |
| core17 | A1_topic_must [P0++E0] | edit has negation | 8 | +0.0 |
| core17 | A1_topic_must [P0++E0] | edit has no negation | 12 | +1.1 |
| core17 | A1_topic_must [P0++E0] | adds >=1 MUST_NOT (P0+ count) | 10 | +0.9 |
| core17 | A1_topic_must [P0++E0] | adds no MUST_NOT | 10 | +0.5 |
| core17 | A1_topic_must [P0++E0] | <=2 constraints | 15 | +1.3 |
| core17 | A1_topic_must [P0++E0] | 3-4 constraints | 3 | -1.9 |
| core17 | A1_topic_must [P0++E0] | >=5 constraints | 2 | +0.0 |
| core17 | A2_topic_must_not [P0++E0] | edit has negation | 8 | +24.1 |
| core17 | A2_topic_must_not [P0++E0] | edit has no negation | 12 | +11.7 |
| core17 | A2_topic_must_not [P0++E0] | adds >=1 MUST_NOT (P0+ count) | 10 | +33.3 |
| core17 | A2_topic_must_not [P0++E0] | adds no MUST_NOT | 10 | +0.0 |
| core17 | A2_topic_must_not [P0++E0] | <=2 constraints | 15 | +15.5 |
| core17 | A2_topic_must_not [P0++E0] | 3-4 constraints | 3 | +17.1 |
| core17 | A2_topic_must_not [P0++E0] | >=5 constraints | 2 | +24.9 |
| core17 | A3_topic_must_must_not [P0++E0] | edit has negation | 8 | +24.4 |
| core17 | A3_topic_must_must_not [P0++E0] | edit has no negation | 12 | +14.2 |
| core17 | A3_topic_must_must_not [P0++E0] | adds >=1 MUST_NOT (P0+ count) | 10 | +36.1 |
| core17 | A3_topic_must_must_not [P0++E0] | adds no MUST_NOT | 10 | +0.4 |
| core17 | A3_topic_must_must_not [P0++E0] | <=2 constraints | 15 | +19.0 |
| core17 | A3_topic_must_must_not [P0++E0] | 3-4 constraints | 3 | +10.7 |
| core17 | A3_topic_must_must_not [P0++E0] | >=5 constraints | 2 | +24.2 |
| core17 | A4_full [P0++E0] | edit has negation | 8 | +24.4 |
| core17 | A4_full [P0++E0] | edit has no negation | 12 | +14.2 |
| core17 | A4_full [P0++E0] | adds >=1 MUST_NOT (P0+ count) | 10 | +36.1 |
| core17 | A4_full [P0++E0] | adds no MUST_NOT | 10 | +0.4 |
| core17 | A4_full [P0++E0] | <=2 constraints | 15 | +19.0 |
| core17 | A4_full [P0++E0] | 3-4 constraints | 3 | +10.7 |
| core17 | A4_full [P0++E0] | >=5 constraints | 2 | +24.2 |
| core17 | A0_topic [P0++E0 learned] | edit has negation | 8 | +0.0 |
| core17 | A0_topic [P0++E0 learned] | edit has no negation | 12 | +0.0 |
| core17 | A0_topic [P0++E0 learned] | adds >=1 MUST_NOT (P0+ count) | 10 | +0.0 |
| core17 | A0_topic [P0++E0 learned] | adds no MUST_NOT | 10 | +0.0 |
| core17 | A0_topic [P0++E0 learned] | <=2 constraints | 15 | +0.0 |
| core17 | A0_topic [P0++E0 learned] | 3-4 constraints | 3 | +0.0 |
| core17 | A0_topic [P0++E0 learned] | >=5 constraints | 2 | +0.0 |
| core17 | A1_topic_must [P0++E0 learned] | edit has negation | 8 | +0.0 |
| core17 | A1_topic_must [P0++E0 learned] | edit has no negation | 12 | +0.3 |
| core17 | A1_topic_must [P0++E0 learned] | adds >=1 MUST_NOT (P0+ count) | 10 | +0.9 |
| core17 | A1_topic_must [P0++E0 learned] | adds no MUST_NOT | 10 | -0.5 |
| core17 | A1_topic_must [P0++E0 learned] | <=2 constraints | 15 | +0.7 |
| core17 | A1_topic_must [P0++E0 learned] | 3-4 constraints | 3 | -2.3 |
| core17 | A1_topic_must [P0++E0 learned] | >=5 constraints | 2 | +0.0 |
| core17 | A2_topic_must_not [P0++E0 learned] | edit has negation | 8 | +16.8 |
| core17 | A2_topic_must_not [P0++E0 learned] | edit has no negation | 12 | +3.3 |
| core17 | A2_topic_must_not [P0++E0 learned] | adds >=1 MUST_NOT (P0+ count) | 10 | +17.3 |
| core17 | A2_topic_must_not [P0++E0 learned] | adds no MUST_NOT | 10 | +0.0 |
| core17 | A2_topic_must_not [P0++E0 learned] | <=2 constraints | 15 | +9.5 |
| core17 | A2_topic_must_not [P0++E0 learned] | 3-4 constraints | 3 | +6.0 |
| core17 | A2_topic_must_not [P0++E0 learned] | >=5 constraints | 2 | +6.7 |
| core17 | A3_topic_must_must_not [P0++E0 learned] | edit has negation | 8 | +17.0 |
| core17 | A3_topic_must_must_not [P0++E0 learned] | edit has no negation | 12 | +4.1 |
| core17 | A3_topic_must_must_not [P0++E0 learned] | adds >=1 MUST_NOT (P0+ count) | 10 | +19.1 |
| core17 | A3_topic_must_must_not [P0++E0 learned] | adds no MUST_NOT | 10 | -0.6 |
| core17 | A3_topic_must_must_not [P0++E0 learned] | <=2 constraints | 15 | +10.9 |
| core17 | A3_topic_must_must_not [P0++E0 learned] | 3-4 constraints | 3 | +3.0 |
| core17 | A3_topic_must_must_not [P0++E0 learned] | >=5 constraints | 2 | +6.8 |
| core17 | A4_full [P0++E0 learned] | edit has negation | 8 | +17.0 |
| core17 | A4_full [P0++E0 learned] | edit has no negation | 12 | +4.1 |
| core17 | A4_full [P0++E0 learned] | adds >=1 MUST_NOT (P0+ count) | 10 | +19.1 |
| core17 | A4_full [P0++E0 learned] | adds no MUST_NOT | 10 | -0.6 |
| core17 | A4_full [P0++E0 learned] | <=2 constraints | 15 | +10.9 |
| core17 | A4_full [P0++E0 learned] | 3-4 constraints | 3 | +3.0 |
| core17 | A4_full [P0++E0 learned] | >=5 constraints | 2 | +6.8 |
| core17 | B1_dense_query | edit has negation | 8 | +0.0 |
| core17 | B1_dense_query | edit has no negation | 12 | +0.0 |
| core17 | B1_dense_query | adds >=1 MUST_NOT (P0+ count) | 10 | +0.0 |
| core17 | B1_dense_query | adds no MUST_NOT | 10 | +0.0 |
| core17 | B1_dense_query | <=2 constraints | 15 | +0.0 |
| core17 | B1_dense_query | 3-4 constraints | 3 | +0.0 |
| core17 | B1_dense_query | >=5 constraints | 2 | +0.0 |
| core17 | B1b_dense_query_plus_instruction | edit has negation | 8 | -2.2 |
| core17 | B1b_dense_query_plus_instruction | edit has no negation | 12 | -3.4 |
| core17 | B1b_dense_query_plus_instruction | adds >=1 MUST_NOT (P0+ count) | 10 | -9.5 |
| core17 | B1b_dense_query_plus_instruction | adds no MUST_NOT | 10 | +3.6 |
| core17 | B1b_dense_query_plus_instruction | <=2 constraints | 15 | -2.1 |
| core17 | B1b_dense_query_plus_instruction | 3-4 constraints | 3 | +1.8 |
| core17 | B1b_dense_query_plus_instruction | >=5 constraints | 2 | -15.9 |
| news21 | B0_bm25_query | edit has negation | 15 | +0.0 |
| news21 | B0_bm25_query | edit has no negation | 17 | +0.0 |
| news21 | B0_bm25_query | adds >=1 MUST_NOT (P0+ count) | 15 | +0.0 |
| news21 | B0_bm25_query | adds no MUST_NOT | 17 | +0.0 |
| news21 | B0_bm25_query | <=2 constraints | 28 | +0.0 |
| news21 | B0_bm25_query | 3-4 constraints | 4 | +0.0 |
| news21 | B2_bm25_query_plus_instruction | edit has negation | 15 | -4.5 |
| news21 | B2_bm25_query_plus_instruction | edit has no negation | 17 | +0.1 |
| news21 | B2_bm25_query_plus_instruction | adds >=1 MUST_NOT (P0+ count) | 15 | -4.4 |
| news21 | B2_bm25_query_plus_instruction | adds no MUST_NOT | 17 | -0.0 |
| news21 | B2_bm25_query_plus_instruction | <=2 constraints | 28 | -2.4 |
| news21 | B2_bm25_query_plus_instruction | 3-4 constraints | 4 | +0.5 |
| news21 | A0_topic [P1+E2] | edit has negation | 15 | -8.7 |
| news21 | A0_topic [P1+E2] | edit has no negation | 17 | -2.6 |
| news21 | A0_topic [P1+E2] | adds >=1 MUST_NOT (P0+ count) | 15 | -6.1 |
| news21 | A0_topic [P1+E2] | adds no MUST_NOT | 17 | -4.9 |
| news21 | A0_topic [P1+E2] | <=2 constraints | 28 | -3.8 |
| news21 | A0_topic [P1+E2] | 3-4 constraints | 4 | -16.8 |
| news21 | A1_topic_must [P1+E2] | edit has negation | 15 | -12.6 |
| news21 | A1_topic_must [P1+E2] | edit has no negation | 17 | +2.9 |
| news21 | A1_topic_must [P1+E2] | adds >=1 MUST_NOT (P0+ count) | 15 | -11.2 |
| news21 | A1_topic_must [P1+E2] | adds no MUST_NOT | 17 | +1.6 |
| news21 | A1_topic_must [P1+E2] | <=2 constraints | 28 | -5.2 |
| news21 | A1_topic_must [P1+E2] | 3-4 constraints | 4 | +1.2 |
| news21 | A2_topic_must_not [P1+E2] | edit has negation | 15 | -5.5 |
| news21 | A2_topic_must_not [P1+E2] | edit has no negation | 17 | -3.0 |
| news21 | A2_topic_must_not [P1+E2] | adds >=1 MUST_NOT (P0+ count) | 15 | -2.5 |
| news21 | A2_topic_must_not [P1+E2] | adds no MUST_NOT | 17 | -5.7 |
| news21 | A2_topic_must_not [P1+E2] | <=2 constraints | 28 | -1.8 |
| news21 | A2_topic_must_not [P1+E2] | 3-4 constraints | 4 | -21.2 |
| news21 | A3_topic_must_must_not [P1+E2] | edit has negation | 15 | -7.5 |
| news21 | A3_topic_must_must_not [P1+E2] | edit has no negation | 17 | +1.6 |
| news21 | A3_topic_must_must_not [P1+E2] | adds >=1 MUST_NOT (P0+ count) | 15 | -6.0 |
| news21 | A3_topic_must_must_not [P1+E2] | adds no MUST_NOT | 17 | +0.3 |
| news21 | A3_topic_must_must_not [P1+E2] | <=2 constraints | 28 | -2.1 |
| news21 | A3_topic_must_must_not [P1+E2] | 3-4 constraints | 4 | -6.8 |
| news21 | A4_full [P1+E2] | edit has negation | 15 | -7.5 |
| news21 | A4_full [P1+E2] | edit has no negation | 17 | +1.6 |
| news21 | A4_full [P1+E2] | adds >=1 MUST_NOT (P0+ count) | 15 | -6.0 |
| news21 | A4_full [P1+E2] | adds no MUST_NOT | 17 | +0.3 |
| news21 | A4_full [P1+E2] | <=2 constraints | 28 | -2.1 |
| news21 | A4_full [P1+E2] | 3-4 constraints | 4 | -6.8 |
| news21 | A0_topic [P1+E2 learned] | edit has negation | 15 | -8.7 |
| news21 | A0_topic [P1+E2 learned] | edit has no negation | 17 | -2.6 |
| news21 | A0_topic [P1+E2 learned] | adds >=1 MUST_NOT (P0+ count) | 15 | -6.1 |
| news21 | A0_topic [P1+E2 learned] | adds no MUST_NOT | 17 | -4.9 |
| news21 | A0_topic [P1+E2 learned] | <=2 constraints | 28 | -3.8 |
| news21 | A0_topic [P1+E2 learned] | 3-4 constraints | 4 | -16.8 |
| news21 | A1_topic_must [P1+E2 learned] | edit has negation | 15 | -13.4 |
| news21 | A1_topic_must [P1+E2 learned] | edit has no negation | 17 | +2.9 |
| news21 | A1_topic_must [P1+E2 learned] | adds >=1 MUST_NOT (P0+ count) | 15 | -11.9 |
| news21 | A1_topic_must [P1+E2 learned] | adds no MUST_NOT | 17 | +1.7 |
| news21 | A1_topic_must [P1+E2 learned] | <=2 constraints | 28 | -5.6 |
| news21 | A1_topic_must [P1+E2 learned] | 3-4 constraints | 4 | +1.5 |
| news21 | A2_topic_must_not [P1+E2 learned] | edit has negation | 15 | -7.8 |
| news21 | A2_topic_must_not [P1+E2 learned] | edit has no negation | 17 | -2.6 |
| news21 | A2_topic_must_not [P1+E2 learned] | adds >=1 MUST_NOT (P0+ count) | 15 | -5.4 |
| news21 | A2_topic_must_not [P1+E2 learned] | adds no MUST_NOT | 17 | -4.8 |
| news21 | A2_topic_must_not [P1+E2 learned] | <=2 constraints | 28 | -3.5 |
| news21 | A2_topic_must_not [P1+E2 learned] | 3-4 constraints | 4 | -15.7 |
| news21 | A3_topic_must_must_not [P1+E2 learned] | edit has negation | 15 | -13.1 |
| news21 | A3_topic_must_must_not [P1+E2 learned] | edit has no negation | 17 | +3.0 |
| news21 | A3_topic_must_must_not [P1+E2 learned] | adds >=1 MUST_NOT (P0+ count) | 15 | -11.7 |
| news21 | A3_topic_must_must_not [P1+E2 learned] | adds no MUST_NOT | 17 | +1.7 |
| news21 | A3_topic_must_must_not [P1+E2 learned] | <=2 constraints | 28 | -5.6 |
| news21 | A3_topic_must_must_not [P1+E2 learned] | 3-4 constraints | 4 | +2.3 |
| news21 | A4_full [P1+E2 learned] | edit has negation | 15 | -13.1 |
| news21 | A4_full [P1+E2 learned] | edit has no negation | 17 | +3.0 |
| news21 | A4_full [P1+E2 learned] | adds >=1 MUST_NOT (P0+ count) | 15 | -11.7 |
| news21 | A4_full [P1+E2 learned] | adds no MUST_NOT | 17 | +1.7 |
| news21 | A4_full [P1+E2 learned] | <=2 constraints | 28 | -5.6 |
| news21 | A4_full [P1+E2 learned] | 3-4 constraints | 4 | +2.3 |
| news21 | A0_topic [P0++E0] | edit has negation | 15 | +0.0 |
| news21 | A0_topic [P0++E0] | edit has no negation | 17 | +0.0 |
| news21 | A0_topic [P0++E0] | adds >=1 MUST_NOT (P0+ count) | 15 | +0.0 |
| news21 | A0_topic [P0++E0] | adds no MUST_NOT | 17 | +0.0 |
| news21 | A0_topic [P0++E0] | <=2 constraints | 28 | +0.0 |
| news21 | A0_topic [P0++E0] | 3-4 constraints | 4 | +0.0 |
| news21 | A1_topic_must [P0++E0] | edit has negation | 15 | +3.3 |
| news21 | A1_topic_must [P0++E0] | edit has no negation | 17 | -2.8 |
| news21 | A1_topic_must [P0++E0] | adds >=1 MUST_NOT (P0+ count) | 15 | +0.0 |
| news21 | A1_topic_must [P0++E0] | adds no MUST_NOT | 17 | +0.1 |
| news21 | A1_topic_must [P0++E0] | <=2 constraints | 28 | +0.2 |
| news21 | A1_topic_must [P0++E0] | 3-4 constraints | 4 | -1.0 |
| news21 | A2_topic_must_not [P0++E0] | edit has negation | 15 | +36.4 |
| news21 | A2_topic_must_not [P0++E0] | edit has no negation | 17 | -0.6 |
| news21 | A2_topic_must_not [P0++E0] | adds >=1 MUST_NOT (P0+ count) | 15 | +35.7 |
| news21 | A2_topic_must_not [P0++E0] | adds no MUST_NOT | 17 | +0.0 |
| news21 | A2_topic_must_not [P0++E0] | <=2 constraints | 28 | +21.0 |
| news21 | A2_topic_must_not [P0++E0] | 3-4 constraints | 4 | -13.5 |
| news21 | A3_topic_must_must_not [P0++E0] | edit has negation | 15 | +39.6 |
| news21 | A3_topic_must_must_not [P0++E0] | edit has no negation | 17 | -5.8 |
| news21 | A3_topic_must_must_not [P0++E0] | adds >=1 MUST_NOT (P0+ count) | 15 | +35.6 |
| news21 | A3_topic_must_must_not [P0++E0] | adds no MUST_NOT | 17 | -2.2 |
| news21 | A3_topic_must_must_not [P0++E0] | <=2 constraints | 28 | +20.7 |
| news21 | A3_topic_must_must_not [P0++E0] | 3-4 constraints | 4 | -20.9 |
| news21 | A4_full [P0++E0] | edit has negation | 15 | +39.6 |
| news21 | A4_full [P0++E0] | edit has no negation | 17 | -5.8 |
| news21 | A4_full [P0++E0] | adds >=1 MUST_NOT (P0+ count) | 15 | +35.6 |
| news21 | A4_full [P0++E0] | adds no MUST_NOT | 17 | -2.2 |
| news21 | A4_full [P0++E0] | <=2 constraints | 28 | +20.7 |
| news21 | A4_full [P0++E0] | 3-4 constraints | 4 | -20.9 |
| news21 | A0_topic [P0++E0 learned] | edit has negation | 15 | +0.0 |
| news21 | A0_topic [P0++E0 learned] | edit has no negation | 17 | +0.0 |
| news21 | A0_topic [P0++E0 learned] | adds >=1 MUST_NOT (P0+ count) | 15 | +0.0 |
| news21 | A0_topic [P0++E0 learned] | adds no MUST_NOT | 17 | +0.0 |
| news21 | A0_topic [P0++E0 learned] | <=2 constraints | 28 | +0.0 |
| news21 | A0_topic [P0++E0 learned] | 3-4 constraints | 4 | +0.0 |
| news21 | A1_topic_must [P0++E0 learned] | edit has negation | 15 | +1.4 |
| news21 | A1_topic_must [P0++E0 learned] | edit has no negation | 17 | -3.5 |
| news21 | A1_topic_must [P0++E0 learned] | adds >=1 MUST_NOT (P0+ count) | 15 | +0.0 |
| news21 | A1_topic_must [P0++E0 learned] | adds no MUST_NOT | 17 | -2.3 |
| news21 | A1_topic_must [P0++E0 learned] | <=2 constraints | 28 | -1.2 |
| news21 | A1_topic_must [P0++E0 learned] | 3-4 constraints | 4 | -1.2 |
| news21 | A2_topic_must_not [P0++E0 learned] | edit has negation | 15 | +19.3 |
| news21 | A2_topic_must_not [P0++E0 learned] | edit has no negation | 17 | +0.3 |
| news21 | A2_topic_must_not [P0++E0 learned] | adds >=1 MUST_NOT (P0+ count) | 15 | +19.7 |
| news21 | A2_topic_must_not [P0++E0 learned] | adds no MUST_NOT | 17 | +0.0 |
| news21 | A2_topic_must_not [P0++E0 learned] | <=2 constraints | 28 | +11.2 |
| news21 | A2_topic_must_not [P0++E0 learned] | 3-4 constraints | 4 | -4.8 |
| news21 | A3_topic_must_must_not [P0++E0 learned] | edit has negation | 15 | +20.3 |
| news21 | A3_topic_must_must_not [P0++E0 learned] | edit has no negation | 17 | -3.6 |
| news21 | A3_topic_must_must_not [P0++E0 learned] | adds >=1 MUST_NOT (P0+ count) | 15 | +19.2 |
| news21 | A3_topic_must_must_not [P0++E0 learned] | adds no MUST_NOT | 17 | -2.6 |
| news21 | A3_topic_must_must_not [P0++E0 learned] | <=2 constraints | 28 | +9.7 |
| news21 | A3_topic_must_must_not [P0++E0 learned] | 3-4 constraints | 4 | -6.7 |
| news21 | A4_full [P0++E0 learned] | edit has negation | 15 | +20.3 |
| news21 | A4_full [P0++E0 learned] | edit has no negation | 17 | -3.6 |
| news21 | A4_full [P0++E0 learned] | adds >=1 MUST_NOT (P0+ count) | 15 | +19.2 |
| news21 | A4_full [P0++E0 learned] | adds no MUST_NOT | 17 | -2.6 |
| news21 | A4_full [P0++E0 learned] | <=2 constraints | 28 | +9.7 |
| news21 | A4_full [P0++E0 learned] | 3-4 constraints | 4 | -6.7 |
| news21 | B1_dense_query | edit has negation | 15 | +0.0 |
| news21 | B1_dense_query | edit has no negation | 17 | +0.0 |
| news21 | B1_dense_query | adds >=1 MUST_NOT (P0+ count) | 15 | +0.0 |
| news21 | B1_dense_query | adds no MUST_NOT | 17 | +0.0 |
| news21 | B1_dense_query | <=2 constraints | 28 | +0.0 |
| news21 | B1_dense_query | 3-4 constraints | 4 | +0.0 |
| news21 | B1b_dense_query_plus_instruction | edit has negation | 15 | -7.3 |
| news21 | B1b_dense_query_plus_instruction | edit has no negation | 17 | +2.5 |
| news21 | B1b_dense_query_plus_instruction | adds >=1 MUST_NOT (P0+ count) | 15 | -8.3 |
| news21 | B1b_dense_query_plus_instruction | adds no MUST_NOT | 17 | +3.4 |
| news21 | B1b_dense_query_plus_instruction | <=2 constraints | 28 | -1.6 |
| news21 | B1b_dense_query_plus_instruction | 3-4 constraints | 4 | -5.2 |
