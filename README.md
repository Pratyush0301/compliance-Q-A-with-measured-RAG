# Can you trust an assistant that answers questions about EU law?

A question-answering system over the **GDPR, DORA, NIS2 and the AI Act** that cites the article it
used and says when the texts do not contain the answer. The point of the project is the
**measurement**: which retrieval method finds the right article, whether the citations are correct,
whether it refuses when it should, and how long it takes. Everything runs locally with free models.

It is a portfolio project, not legal advice.

## Results (test questions, settings frozen beforehand, run once)

72 questions never used to choose anything: 57 answerable, 15 that the four acts cannot answer.

| Answering setup | Answered with a correct citation | Unanswerable refused | Cited articles that are correct | Median time |
|---|---|---|---|---|
| Quote the top passage (no language model) | 0.63 | 0.87 | 0.73 | 0.1 s |
| **Qwen 2.5 7B, neutral prompt (chosen)** | **0.70** (95% CI 0.58–0.82) | **1.00** (15 of 15) | **0.85** | 2.9 s |
| Qwen, prompt with an example label | 0.74 | 1.00 | 0.72 | 2.3 s |
| Qwen, strict prompt | 0.63 | 1.00 | 0.80 | 1.4 s |

| Retrieval (answerable test questions) | recall@1 | recall@5 | MRR | Median time |
|---|---|---|---|---|
| BM25 (keywords) | 0.38 | 0.63 | 0.52 | 2 ms |
| Dense embeddings | 0.59 | 0.88 | 0.73 | 13 ms |
| Hybrid (rank fusion) | 0.60 | 0.80 | 0.69 | 17 ms |
| **Hybrid + cross-encoder re-ranking (chosen)** | **0.66** | **0.87** | **0.76** | 85 ms |

- **Keyword search is not enough here.** Re-ranking beats BM25 by 0.24 in recall@5 (95% CI 0.11 to
  0.36). The questions are deliberately paraphrased, which favours embeddings.
- **Re-ranking is not clearly better than embeddings alone.** It put the right article first more
  often (0.66 vs 0.59, difference not significant) and was level at recall@5.
- **The language model's gain is mostly in refusing.** On correct citations it was only 0.07 ahead
  of quoting the top passage, which could be chance (95% CI −0.05 to 0.19).
- **A prompt detail changed what got cited.** The example label "[GDPR Art 33]" was sometimes copied
  into answers about other acts. Removing it was chosen on the development questions for citation
  accuracy, although it answered slightly fewer questions.
- **Retrieval is the first thing to fix:** 6 of the 9 wrongly refused questions had not been given
  the right article.
- 15 of 15 refusals is a small sample: the true rate could plausibly be about 0.80.

Full results: [reports/04_final_results.md](reports/04_final_results.md). Development comparisons:
[retrieval](reports/02_retrieval_dev.md), [answering](reports/03_answering_dev.md).

## How it works

1. **Parse** the Official Journal XHTML into 1,687 chunks (article, paragraph, point, annex), with a
   check that no text is lost or duplicated ([reports/01_corpus.md](reports/01_corpus.md)).
2. **Split** long chunks into overlapping windows (1,860 passages).
3. **Retrieve** with BM25 and `BAAI/bge-small-en-v1.5`, fuse the two rankings, and re-rank the top 30
   with `cross-encoder/ms-marco-MiniLM-L-6-v2`.
4. **Answer** with `qwen2.5:7b` through Ollama, from the top 5 passages only, citing their labels or
   replying `NOT COVERED`.
5. **Score** citations and refusals against 145 questions with gold articles, split into development
   and test before any retriever was run.

## Limitations

- **Faithfulness is only spot-checked.** In 20 development answers, 15 were fully supported by the
  cited article, 4 partly (dropped conditions, a misattributed sentence, a contradiction) and 1 was
  a bare citation. The check was done by a language model, not a person
  ([reports/03_review_sample.md](reports/03_review_sample.md)).
- **"Correct citation" overstates usefulness a little.** Found after the final run: of the 40 test
  answers counted as correct, 2 are a bare citation with no text (38 of 57 is 0.67). 4 answers
  also contain `NOT COVERED` after answering, and 7 appear cut off by the length limit.
- **One question writer, no legal review.** The gold articles were checked only by finding a quoted
  phrase in the article; other articles may also answer a question. The unanswerable questions were
  checked after the final run by keyword search, which found no answer to any of them; that is not
  proof that none exists.
- **The texts are the versions as published in the Official Journal**, without later amendments or
  corrections.
- English only; one local model; timings are from one laptop (RTX 4060, 8 GB).

## Run it

Needs Python 3.12, [Ollama](https://ollama.com) and, for reasonable speed, an NVIDIA GPU (the
scripts use CUDA).

```powershell
python -m venv .venv
.venv\Scripts\pip install torch --index-url https://download.pytorch.org/whl/cu128
.venv\Scripts\pip install -e ".[dev]"
ollama pull qwen2.5:7b
.venv\Scripts\python scripts\download_corpus.py
.venv\Scripts\python scripts\build_corpus.py
.venv\Scripts\python scripts\eval_retrieval.py
.venv\Scripts\python scripts\eval_answers.py
.venv\Scripts\pytest
```

`scripts/run_final.py` will not run again while `reports/04_final_run.lock` exists: the test
questions have been used. Generated answers can differ slightly between machines.

## Source and licence

Legal texts: © European Union, [EUR-Lex](https://eur-lex.europa.eu), retrieved through the
Publications Office. Reuse is permitted with acknowledgement (Commission Decision 2011/833/EU). Only
the Official Journal of the European Union is authentic. The texts are not stored in this repository.

Models keep their own licences: `bge-small-en-v1.5` (MIT), `ms-marco-MiniLM-L-6-v2` (Apache 2.0),
`qwen2.5:7b` (Apache 2.0). Code: MIT, see [LICENSE](LICENSE).
