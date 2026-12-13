# Retrieval on the development questions

58 answerable dev questions (article-level metrics; test questions not used).

| unit | method | recall@1 | recall@3 | recall@5 | recall@10 | MRR | median ms | p95 ms |
|---|---|---|---|---|---|---|---|---|
| chunk | bm25 | 0.431 | 0.647 | 0.724 | 0.836 | 0.563 | 4 | 5 |
| chunk | dense | 0.664 | 0.802 | 0.914 | 0.957 | 0.770 | 14 | 17 |
| chunk | hybrid | 0.664 | 0.845 | 0.922 | 0.940 | 0.782 | 18 | 25 |
| chunk | rerank | 0.776 | 0.905 | 0.931 | 0.983 | 0.858 | 168 | 205 |
| window | bm25 | 0.414 | 0.629 | 0.741 | 0.845 | 0.555 | 3 | 5 |
| window | dense | 0.664 | 0.819 | 0.914 | 0.966 | 0.766 | 16 | 18 |
| window | hybrid | 0.664 | 0.853 | 0.914 | 0.931 | 0.780 | 20 | 27 |
| window | rerank | 0.793 | 0.879 | 0.940 | 0.966 | 0.867 | 101 | 126 |
| article | bm25 | 0.440 | 0.638 | 0.750 | 0.871 | 0.580 | 2 | 3 |
| article | dense | 0.655 | 0.828 | 0.922 | 0.948 | 0.766 | 15 | 22 |
| article | hybrid | 0.681 | 0.845 | 0.897 | 0.931 | 0.778 | 16 | 19 |
| article | rerank | 0.784 | 0.879 | 0.931 | 0.966 | 0.852 | 103 | 122 |

Chosen on dev by recall@5, then MRR: **window + rerank**.

Paired bootstrap of recall@5, chosen minus others (same unit):

- vs bm25: +0.198 (95% CI +0.103 to +0.302)
- vs dense: +0.026 (95% CI -0.052 to +0.103)
- vs hybrid: +0.026 (95% CI -0.043 to +0.095)

Can the top score tell unanswerable questions apart? (AUC, 0.5 = no)

- bm25: 0.682
- dense: 0.830
- rerank: 0.854

Index build times: chunk: 1687 passages indexed in 5.4 s; window: 1860 passages indexed in 6.5 s; article: 964 passages indexed in 6.5 s.

Dev questions where the chosen setup misses a gold article in the top 5: 4

- q003 (GDPR:6): What are the lawful grounds that allow an organisation to process personal data?
- q020 (GDPR:3): Does European data protection law apply to a business with no office in the EU that sells to people there?
- q071 (NIS2:26): Which country has authority over a digital infrastructure company operating in several member states?
- q114 (DORA:5, NIS2:20): What management-body responsibilities for security appear in both the finance and cybersecurity rules?
