# DRY RUN on 12 dev questions (not a result)

12 answerable and 0 unanswerable.

## Retrieval

| method | recall@1 | recall@3 | recall@5 | recall@10 | MRR | median ms |
|---|---|---|---|---|---|---|
| bm25 | 0.417 | 0.500 | 0.667 | 0.833 | 0.523 | 3 |
| dense | 0.583 | 0.750 | 0.917 | 0.917 | 0.684 | 14 |
| hybrid | 0.583 | 0.833 | 0.917 | 0.917 | 0.732 | 17 |
| rerank | 0.750 | 0.750 | 0.833 | 0.917 | 0.785 | 86 |

Chosen method minus others, with 95% bootstrap intervals:

- recall@1 vs bm25: 0.33 (0.08 to 0.58)
- recall@5 vs bm25: 0.17 (0.00 to 0.42)
- recall@1 vs dense: 0.17 (-0.17 to 0.50)
- recall@5 vs dense: -0.08 (-0.25 to 0.00)
- recall@1 vs hybrid: 0.17 (0.00 to 0.42)
- recall@5 vs hybrid: -0.08 (-0.25 to 0.00)

## Answering

| setup | correct_cite | cite_precision | cite_retrieved | false_refusal | refusal_unanswerable | balanced | median_s | p95_s |
|---|---|---|---|---|---|---|---|---|
| extractive_gate | 0.67 | 0.73 | 1.00 | 0.08 | nan | nan | 0.09 | 0.10 |
| basic_neutral_k5 (chosen) | 0.83 | 0.83 | 1.00 | 0.17 | nan | nan | 3.50 | 6.67 |
| basic_k5 | 0.83 | 0.77 | 1.00 | 0.17 | nan | nan | 3.57 | 6.82 |
| strict_k5 | 0.75 | 0.69 | 1.00 | 0.25 | nan | nan | 1.65 | 3.76 |

Chosen setup, 95% intervals: correct_cite 0.83 (0.58 to 1.00); refusal on unanswerable nan (nan to nan).

Chosen minus others on correct citations (answerable, paired):

- vs extractive_gate: 0.17 (0.00 to 0.42)
- vs basic_k5: 0.00 (0.00 to 0.00)
- vs strict_k5: 0.08 (0.00 to 0.25)

False refusals: 2, of which the right article was not retrieved: 2.
