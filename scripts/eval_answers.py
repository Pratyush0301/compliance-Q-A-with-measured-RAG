"""Milestone 4: compare answering setups on the DEV questions only.

Answers are cached in data/processed so an interrupted run resumes where it stopped.
"""

import json
import time

from sentence_transformers import CrossEncoder, SentenceTransformer

from crag.answer import (
    PROMPTS,
    REFUSAL,
    best_gate,
    context_block,
    extractive,
    generate,
    score,
)
from crag.config import load_config, resolve
from crag.retrieve import Index, articles, build_passages, search

cfg = load_config()
R, A = cfg["retrieval"], cfg["answering"]
proc, reports = resolve(cfg["paths"]["processed"]), resolve(cfg["paths"]["reports"])
chosen = json.loads((reports / "02_chosen_retrieval.json").read_text())
chunks = [json.loads(x) for x in (proc / "chunks.jsonl").read_text("utf-8").splitlines()]
questions = [json.loads(x) for x in resolve("eval/questions.jsonl").read_text("utf-8").splitlines()]
dev = [q for q in questions if q["split"] == "dev"]

embedder = SentenceTransformer(R["embed_model"], device="cuda")
reranker = CrossEncoder(R["rerank_model"], device="cuda")
passages = build_passages(chunks, chosen["unit"], R["window_chars"], R["window_overlap"])
index = Index(passages, embedder, R["query_prefix"])
search(index, "warm up", chosen["method"], reranker, R["rerank_top"], R["rrf_k"])

hits, search_ms = {}, {}
for q in dev:
    t0 = time.perf_counter()
    hits[q["id"]] = search(
        index, q["question"], chosen["method"], reranker, R["rerank_top"], R["rrf_k"]
    )
    search_ms[q["id"]] = (time.perf_counter() - t0) * 1000
gate = best_gate(
    [hits[q["id"]][0][1] for q in dev if q["gold"]],
    [hits[q["id"]][0][1] for q in dev if not q["gold"]],
)
generate(A, "Reply OK.", "OK")  # load the model before timing


def retrieved(q, k):
    return articles(index, hits[q["id"]][:k])


results = {}
# extractive baseline with the same score gate
results["extractive_gate"] = [
    {
        "id": q["id"],
        "gold": q["gold"],
        "retrieved": retrieved(q, 1),
        "ms": search_ms[q["id"]],
        "answer": extractive(index, hits[q["id"]]) if hits[q["id"]][0][1] >= gate else REFUSAL,
    }
    for q in dev
]
for name, c in A["configs"].items():
    cache = proc / f"answers_dev_{name}.jsonl"
    done = {}
    if cache.exists():
        done = {r["id"]: r for r in map(json.loads, cache.read_text("utf-8").splitlines())}
    for q in dev:
        if q["id"] in done:
            continue
        t0 = time.perf_counter()
        if c["gate"] and hits[q["id"]][0][1] < gate:
            text = REFUSAL
        else:
            user = (
                f"Extracts:\n{context_block(index, hits[q['id']], c['k'])}\n\n"
                f"Question: {q['question']}"
            )
            text = generate(A, PROMPTS[c["prompt"]], user)
        rec = {
            "id": q["id"],
            "gold": q["gold"],
            "retrieved": retrieved(q, c["k"]),
            "ms": search_ms[q["id"]] + (time.perf_counter() - t0) * 1000,
            "answer": text,
        }
        done[q["id"]] = rec
        with open(cache, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    results[name] = [done[q["id"]] for q in dev]
    print(f"{name} done", flush=True)

cols = [
    "correct_cite", "gold_cited", "cite_precision", "cite_retrieved", "no_citation",
    "false_refusal", "refusal_unanswerable", "balanced", "median_s", "p95_s",
]  # fmt: skip
table = {n: score(r) for n, r in results.items()}
n_un = sum(not q["gold"] for q in dev)
report = [
    "# Answering on the development questions",
    "",
    f"{len(dev) - n_un} answerable and {n_un} unanswerable dev questions. Model {A['model']}, "
    f"retrieval {chosen['unit']} + {chosen['method']}. Test questions not used.",
    "",
    "| setup | " + " | ".join(cols) + " |",
    "|---|" + "---|" * len(cols),
]
report += [f"| {n} | " + " | ".join(f"{s[c]:.2f}" for c in cols) + " |" for n, s in table.items()]
best = max(A["configs"], key=lambda n: (table[n]["balanced"], table[n]["cite_precision"]))
report += [
    "",
    "- correct_cite: answerable questions answered with at least one gold article cited.",
    "- cite_precision: cited articles that are gold. cite_retrieved: cited articles that were in "
    "the extracts. balanced: mean of correct_cite and refusal_unanswerable.",
    f"- Score gate: refuse when the top re-ranker score is below {gate:.2f}. It was fitted on "
    "these same questions, so the gated rows are optimistic.",
    "",
    f"Chosen by balanced score: **{best}**.",
]
text = "\n".join(report)
(reports / "03_answering_dev.md").write_text(text + "\n", encoding="utf-8")
(reports / "03_chosen_answering.json").write_text(
    json.dumps({"config": best, **A["configs"][best], "gate_threshold": gate}), encoding="utf-8"
)
print(text)
