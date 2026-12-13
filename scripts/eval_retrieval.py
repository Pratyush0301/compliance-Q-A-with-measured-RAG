"""Milestone 3: compare retrievers and passage units on the DEV questions only."""

import json
import time

import numpy as np
from sentence_transformers import CrossEncoder, SentenceTransformer

from crag.config import load_config, resolve
from crag.retrieve import Index, articles, build_passages, recall_at, reciprocal_rank, search

cfg = load_config()
R = cfg["retrieval"]
chunks = [
    json.loads(line)
    for line in (resolve(cfg["paths"]["processed"]) / "chunks.jsonl")
    .read_text("utf-8")
    .splitlines()
]
questions = [
    json.loads(line) for line in resolve("eval/questions.jsonl").read_text("utf-8").splitlines()
]
dev = [q for q in questions if q["split"] == "dev"]
ans = [q for q in dev if q["gold"]]

embedder = SentenceTransformer(R["embed_model"], device="cuda")
reranker = CrossEncoder(R["rerank_model"], device="cuda")
rows, per_q, top_scores, built = [], {}, {}, []
for unit in ("chunk", "window", "article"):
    passages = build_passages(chunks, unit, R["window_chars"], R["window_overlap"])
    t0 = time.perf_counter()
    index = Index(passages, embedder, R["query_prefix"])
    built.append(f"{unit}: {len(passages)} passages indexed in {time.perf_counter() - t0:.1f} s")
    search(index, "warm up", "rerank", reranker, R["rerank_top"], R["rrf_k"])
    for method in ("bm25", "dense", "hybrid", "rerank"):
        ranked, ms, top = [], [], {}
        for q in dev:
            t0 = time.perf_counter()
            hits = search(index, q["question"], method, reranker, R["rerank_top"], R["rrf_k"])
            ms.append((time.perf_counter() - t0) * 1000)
            top[q["id"]] = hits[0][1]
            if q["gold"]:
                ranked.append(articles(index, hits))
        rec = {
            k: [recall_at(r, q["gold"], k) for r, q in zip(ranked, ans, strict=True)]
            for k in (1, 3, 5, 10)
        }
        rr = [reciprocal_rank(r, q["gold"]) for r, q in zip(ranked, ans, strict=True)]
        per_q[(unit, method)] = np.array(rec[5])
        top_scores[(unit, method)] = top
        rows.append(
            (unit, method, *[np.mean(rec[k]) for k in (1, 3, 5, 10)], np.mean(rr),
             np.median(ms), np.percentile(ms, 95))
        )  # fmt: skip

report = [
    "# Retrieval on the development questions",
    "",
    f"{len(ans)} answerable dev questions (article-level metrics; test questions not used).",
    "",
    "| unit | method | recall@1 | recall@3 | recall@5 | recall@10 | MRR | median ms | p95 ms |",
    "|---|---|---|---|---|---|---|---|---|",
]
for u, m, r1, r3, r5, r10, mrr, med, p95 in rows:
    report.append(
        f"| {u} | {m} | {r1:.3f} | {r3:.3f} | {r5:.3f} | {r10:.3f} | {mrr:.3f} "
        f"| {med:.0f} | {p95:.0f} |"
    )
best = max(rows, key=lambda r: (round(r[4], 6), r[6]))  # recall@5, then MRR
key = (best[0], best[1])
rng = np.random.default_rng(cfg["seed"])
report += ["", f"Chosen on dev by recall@5, then MRR: **{best[0]} + {best[1]}**.", ""]
report += ["Paired bootstrap of recall@5, chosen minus others (same unit):", ""]
for m in ("bm25", "dense", "hybrid", "rerank"):
    if m == best[1]:
        continue
    d = per_q[key] - per_q[(best[0], m)]
    boot = d[rng.integers(0, len(d), (4000, len(d)))].mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    report.append(f"- vs {m}: {d.mean():+.3f} (95% CI {lo:+.3f} to {hi:+.3f})")


def auc(pos, neg):
    return float(np.mean([(p > n) + 0.5 * (p == n) for p in pos for n in neg]))


report += ["", "Can the top score tell unanswerable questions apart? (AUC, 0.5 = no)", ""]
for m in ("bm25", "dense", "rerank"):
    t = top_scores[(best[0], m)]
    a = auc([t[q["id"]] for q in ans], [t[q["id"]] for q in dev if not q["gold"]])
    report.append(f"- {m}: {a:.3f}")
report += ["", "Index build times: " + "; ".join(built) + ".", ""]
misses = [q for q, r in zip(ans, per_q[key], strict=True) if r < 1]
report += [
    f"Dev questions where the chosen setup misses a gold article in the top 5: {len(misses)}",
    "",
]
report += [f"- {q['id']} ({', '.join(q['gold'])}): {q['question']}" for q in misses]
text = "\n".join(report)
(resolve(cfg["paths"]["reports"]) / "02_retrieval_dev.md").write_text(text + "\n", encoding="utf-8")
(resolve(cfg["paths"]["reports"]) / "02_chosen_retrieval.json").write_text(
    json.dumps({"unit": best[0], "method": best[1]}), encoding="utf-8"
)
print(text)
