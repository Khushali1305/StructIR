# Data dictionary

## Inputs (downloaded, never committed; `data/raw/eval_mteb1.7.27/<task>/`)
| File | Fields used | Notes |
|---|---|---|
| `queries.jsonl` | `_id`, `text` (query), `instruction_og`, `instruction_changed` | one row per pair |
| `corpus.jsonl` | `_id`, `title`, `text` | passages (chunks, ids like `FBIS3-10017_1`); passage text = title + " " + text |
| `top_ranked.jsonl` | `qid`, `pid` | official rerank pool, 1000 per query, file order kept |
| `qrels_og/test.jsonl`, `qrels_changed/test.jsonl` | `query-id`, `corpus-id`, `score` | graded; relevant = grade > 0; the `.tsv` files are NOT used (audit §7) |

## Intermediate files (`data/intermediate/`, local)
| File | One record = | Fields |
|---|---|---|
| `structure_<parser>.jsonl` | one pair and variant | `pair_id` ("task/qid"), `variant` (og/changed), `need` (InformationNeed dict: topic, must, must_not, conditional, ambiguities, source, annotation_status; atoms carry `start_char`, `end_char` and `evidence_quote`) |
| `evidence_<judge>_<parser>.jsonl` | one pair and passage | `pair_id`, `doc_id`, `labels` {atom evidence_quote: "true"/"false"/"unknown"} (labels describe the condition, not relevance; roles are applied by the AST) |
| `bm25_cache/<task>_<hash>.json` | one pair | official BM25 scores for query / query+og / query+changed, in pool order (numbers only) |
| `neural_cache/...` | one pair | B1/B3 scores per method and variant |
| `llm_cache.db` | one prompt | sqlite cache of LLM responses (resumable runs) |

## Run artifacts (`experiments/runs/<run_id>/`, README §9.1)
`config_resolved.yaml`, `manifest.json` (environment, dataset hash, candidate-pool hash, parser, evidence, protocol hash),
`predictions.trec`, `metrics.json`, `per_topic.jsonl`, `parser_outputs.jsonl` and `constraint_evidence.jsonl` (non-UNKNOWN labels only), `errors.log` (fallbacks).
Run ids: `structir_<task>_<method>_<tag>_seed<seed>` and `baseline_<task>_<method>_seed<seed>`.

## Metric keys (`metrics.json`)
`p_mrr` (primary, tie-break doc_id_desc), `p_mrr_insertion_tiebreak`, `map_og` / `ndcg5_og` (corrected: original ranking vs original qrels),
`map_og_on_changed_qrels` / `ndcg5_og_on_changed_qrels` (paper-protocol), `map_changed` / `ndcg5_changed` (supplementary), `n_pairs`, `n_changed_instances`.
All stored as fractions; reports show ×100.
