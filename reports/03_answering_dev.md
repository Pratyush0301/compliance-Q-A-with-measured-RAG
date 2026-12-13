# Answering on the development questions

58 answerable and 15 unanswerable dev questions. Model qwen2.5:7b, retrieval window + rerank. Test questions not used.

| setup | correct_cite | gold_cited | cite_precision | cite_retrieved | no_citation | false_refusal | refusal_unanswerable | balanced | median_s | p95_s |
|---|---|---|---|---|---|---|---|---|---|---|
| extractive_gate | 0.74 | 0.72 | 0.83 | 1.00 | 0.00 | 0.10 | 0.73 | 0.74 | 0.10 | 0.11 |
| basic_k5 | 0.83 | 0.83 | 0.89 | 0.98 | 0.00 | 0.16 | 0.93 | 0.88 | 2.83 | 7.84 |
| strict_k5 | 0.69 | 0.69 | 0.83 | 0.94 | 0.00 | 0.29 | 1.00 | 0.84 | 1.24 | 3.02 |
| strict_k8 | 0.66 | 0.66 | 0.86 | 0.98 | 0.03 | 0.31 | 1.00 | 0.83 | 1.52 | 3.03 |
| strict_k5_gate | 0.62 | 0.62 | 0.86 | 0.93 | 0.00 | 0.34 | 1.00 | 0.81 | 0.93 | 2.49 |
| basic_neutral_k5 | 0.79 | 0.79 | 0.94 | 1.00 | 0.00 | 0.21 | 0.93 | 0.86 | 2.32 | 6.73 |
| strict_neutral_k5 | 0.62 | 0.62 | 0.80 | 1.00 | 0.03 | 0.36 | 1.00 | 0.81 | 1.02 | 3.09 |

- correct_cite: answerable questions answered with at least one gold article cited.
- cite_precision: cited articles that are gold. cite_retrieved: cited articles that were in the extracts. balanced: mean of correct_cite and refusal_unanswerable.
- Score gate: refuse when the top re-ranker score is below -0.99. It was fitted on these same questions, so the gated rows are optimistic.

Chosen by balanced score: **basic_k5**.
