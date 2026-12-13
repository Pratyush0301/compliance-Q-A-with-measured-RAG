# FINAL on the test questions

57 answerable and 15 unanswerable.

## Retrieval

| method | recall@1 | recall@3 | recall@5 | recall@10 | MRR | median ms |
|---|---|---|---|---|---|---|
| bm25 | 0.377 | 0.596 | 0.632 | 0.719 | 0.519 | 2 |
| dense | 0.588 | 0.789 | 0.877 | 0.930 | 0.725 | 13 |
| hybrid | 0.596 | 0.711 | 0.798 | 0.886 | 0.691 | 17 |
| rerank | 0.658 | 0.789 | 0.868 | 0.904 | 0.755 | 85 |

Chosen method minus others, with 95% bootstrap intervals:

- recall@1 vs bm25: 0.28 (0.16 to 0.40)
- recall@5 vs bm25: 0.24 (0.11 to 0.36)
- recall@1 vs dense: 0.07 (-0.08 to 0.22)
- recall@5 vs dense: -0.01 (-0.11 to 0.08)
- recall@1 vs hybrid: 0.06 (-0.04 to 0.17)
- recall@5 vs hybrid: 0.07 (0.00 to 0.15)

## Answering

| setup | correct_cite | cite_precision | cite_retrieved | false_refusal | refusal_unanswerable | balanced | median_s | p95_s |
|---|---|---|---|---|---|---|---|---|
| extractive_gate | 0.63 | 0.73 | 1.00 | 0.14 | 0.87 | 0.75 | 0.08 | 0.10 |
| basic_neutral_k5 (chosen) | 0.70 | 0.85 | 1.00 | 0.16 | 1.00 | 0.85 | 2.89 | 6.77 |
| basic_k5 | 0.74 | 0.72 | 0.95 | 0.16 | 1.00 | 0.87 | 2.33 | 6.05 |
| strict_k5 | 0.63 | 0.80 | 0.98 | 0.25 | 1.00 | 0.82 | 1.41 | 2.83 |

Chosen setup, 95% intervals: correct_cite 0.70 (0.58 to 0.82); refusal on unanswerable 1.00 (1.00 to 1.00).

Chosen minus others on correct citations (answerable, paired):

- vs extractive_gate: 0.07 (-0.05 to 0.19)
- vs basic_k5: -0.04 (-0.12 to 0.05)
- vs strict_k5: 0.07 (-0.04 to 0.18)

False refusals: 9, of which the right article was not retrieved: 6.

Note, added after the run: the 1.00 to 1.00 interval is an artefact of bootstrapping 15 successes out of 15. By the rule of three, the true refusal rate could plausibly be as low as about 0.80.
