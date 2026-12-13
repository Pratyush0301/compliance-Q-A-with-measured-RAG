# Project C plan: compliance Q&A over EU law, with measured RAG

## Question

Can a small, free, locally run system answer compliance questions about EU law with correct
article citations, and say "not covered" when the answer is not in the texts? How good is each
part, measured?

## Corpus and reuse terms

English texts from EUR-Lex:

| Act | CELEX |
|---|---|
| General Data Protection Regulation (GDPR) | 32016R0679 |
| Digital Operational Resilience Act (DORA) | 32022R2554 |
| NIS2 Directive | 32022L2555 |
| AI Act | 32024R1689 |

The four overlap (incident reporting, risk management, fines), which makes retrieval harder and
more realistic.

Reuse terms, from the EUR-Lex legal notice (checked 13 December 2026): legal documents may be
reused for commercial or non-commercial purposes unless otherwise specified, under Commission
Decision 2011/833/EU; editorial content and consolidated texts are CC BY 4.0. The source will be
acknowledged. The original Official Journal versions are used; later corrigenda and amendments
are not applied, and this is stated as a limitation.

## Method

1. Parse each act into articles and paragraphs, keeping act, article number and title.
2. Retrieval: BM25, dense embeddings (sentence-transformers), hybrid, and hybrid with a
   cross-encoder re-ranker. Chunking choices are compared.
3. Answering: a small local model through Ollama that must cite article numbers and refuse when
   the context does not support an answer. An extractive baseline (quote the top passage) is the
   floor.
4. Evaluation set: questions with gold articles, plus unanswerable questions (topics the four
   acts do not regulate, and plausible but absent details). Split into a development part for
   tuning and a test part scored once.

## Metrics

- Retrieval: recall@k and MRR at article level.
- Answers: share of correct citations, share of cited articles that were retrieved, refusal rate
  on unanswerable questions, false refusals on answerable ones, and a manually checked sample for
  faithfulness.
- Latency: median and 95th percentile per stage, on a laptop GPU (RTX 4060, 8 GB).

## Limits

This is a study of retrieval and grounding, not legal advice. Questions are written from the
texts, so they may be easier than real user questions; a sample should be reviewed by hand.
