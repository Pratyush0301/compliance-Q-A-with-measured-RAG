"""Milestone 5: score the TEST questions once with frozen settings.

python scripts/run_final.py --dry-run   same code on the dev questions; writes the frozen file
python scripts/run_final.py             the real run: refuses without a frozen file, if any
                                        setting or input changed, or if it already ran
"""

import argparse
import datetime as dt
import hashlib
import json
import sys
import time

import numpy as np
from sentence_transformers import CrossEncoder, SentenceTransformer

from crag.answer import (
    PROMPTS,
    REFUSAL,
    context_block,
    extractive,
    generate,
    is_refusal,
    parse_citations,
    score,
)
from crag.config import load_config, resolve
from crag.retrieve import Index, articles, build_passages, recall_at, reciprocal_rank, search

ap = argparse.ArgumentParser()
ap.add_argument("--dry-run", action="store_true")
dry = ap.parse_args().dry_run

cfg = load_config()
R, A, F = cfg["retrieval"], cfg["answering"], cfg["final"]
proc, reports = resolve(cfg["paths"]["processed"]), resolve(cfg["paths"]["reports"])
chunk_file, q_file = proc / "chunks.jsonl", resolve("eval/questions.jsonl")
chosen = json.loads((reports / "02_chosen_retrieval.json").read_text())
names = [F["answering"], *F["compare"]]


def sha(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


settings = {
    "retrieval": {**R, **chosen},
    "model": A["model"],
    "num_ctx": A["num_ctx"],
    "max_tokens": A["max_tokens"],
    "answering": {
        n: {**A["configs"][n], "system": PROMPTS[A["configs"][n]["prompt"]]} for n in names
    },
    "final": F,
    "questions_sha256": sha(q_file),
    "chunks_sha256": sha(chunk_file),
}
frozen, lock = resolve(F["frozen_file"]), resolve(F["lock_file"])
if not frozen.exists():
    if not dry:
        sys.exit("No frozen settings file: run --dry-run first.")
    frozen.write_text(json.dumps(settings, indent=2, sort_keys=True), encoding="utf-8")
    print(f"wrote {frozen.name}")
elif json.loads(frozen.read_text("utf-8")) != json.loads(json.dumps(settings)):
    sys.exit("Settings or inputs differ from the frozen file; not running.")
if not dry and lock.exists():
    sys.exit(f"{lock.name} exists: the final run was already done.")

generate(A, "Reply OK.", "OK")  # fails here, before the lock, if the model server is down
embedder = SentenceTransformer(R["embed_model"], device="cuda")
reranker = CrossEncoder(R["rerank_model"], device="cuda")
chunks = [json.loads(x) for x in chunk_file.read_text("utf-8").splitlines()]
index = Index(
    build_passages(chunks, chosen["unit"], R["window_chars"], R["window_overlap"]),
    embedder,
    R["query_prefix"],
)
search(index, "warm up", "rerank", reranker, R["rerank_top"], R["rrf_k"])
if not dry:
    lock.write_text(f"final run started {dt.datetime.now():%Y-%m-%d %H:%M}\n", encoding="utf-8")

split = "dev" if dry else "test"
questions = [json.loads(x) for x in q_file.read_text("utf-8").splitlines()]
qs = [q for q in questions if q["split"] == split]
if dry:
    qs = qs[:12]
ans = [q for q in qs if q["gold"]]
rng = np.random.default_rng(cfg["seed"])


def ci(values):
    v = np.asarray(values, float)
    boot = v[rng.integers(0, len(v), (4000, len(v)))].mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return f"{v.mean():.2f} ({lo:.2f} to {hi:.2f})"


title = "DRY RUN on 12 dev questions (not a result)" if dry else "FINAL on the test questions"
rep = [f"# {title}", "", f"{len(ans)} answerable and {len(qs) - len(ans)} unanswerable.", ""]

# retrieval
rep += [
    "## Retrieval",
    "",
    "| method | recall@1 | recall@3 | recall@5 | recall@10 | MRR | median ms |",
]
rep += ["|---|---|---|---|---|---|---|"]
r5, r1, hits = {}, {}, {}
for method in ("bm25", "dense", "hybrid", "rerank"):
    ranked, ms = [], []
    for q in qs:
        t0 = time.perf_counter()
        h = search(index, q["question"], method, reranker, R["rerank_top"], R["rrf_k"])
        ms.append((time.perf_counter() - t0) * 1000)
        if method == chosen["method"]:
            hits[q["id"]] = (h, ms[-1])
        if q["gold"]:
            ranked.append(articles(index, h))
    pairs = list(zip(ranked, ans, strict=True))
    rec = {k: [recall_at(r, q["gold"], k) for r, q in pairs] for k in (1, 3, 5, 10)}
    r1[method], r5[method] = np.array(rec[1]), np.array(rec[5])
    mrr = np.mean([reciprocal_rank(r, q["gold"]) for r, q in pairs])
    rep.append(
        f"| {method} | " + " | ".join(f"{np.mean(rec[k]):.3f}" for k in (1, 3, 5, 10))
        + f" | {mrr:.3f} | {np.median(ms):.0f} |"
    )  # fmt: skip
rep += ["", "Chosen method minus others, with 95% bootstrap intervals:", ""]
for m in ("bm25", "dense", "hybrid"):
    for label, table in (("recall@1", r1), ("recall@5", r5)):
        rep.append(f"- {label} vs {m}: {ci(table[chosen['method']] - table[m])}")

# answering
results = {"extractive_gate": []}
for q in qs:
    h, ms = hits[q["id"]]
    text = extractive(index, h) if h[0][1] >= F["gate_threshold"] else REFUSAL
    results["extractive_gate"].append(
        {
            "id": q["id"],
            "gold": q["gold"],
            "retrieved": articles(index, h[:1]),
            "ms": ms,
            "answer": text,
        }
    )
for name in names:
    c = A["configs"][name]
    results[name] = []
    for q in qs:
        h, ms = hits[q["id"]]
        t0 = time.perf_counter()
        user = f"Extracts:\n{context_block(index, h, c['k'])}\n\nQuestion: {q['question']}"
        text = generate(A, PROMPTS[c["prompt"]], user)
        results[name].append(
            {
                "id": q["id"],
                "gold": q["gold"],
                "retrieved": articles(index, h[: c["k"]]),
                "ms": ms + (time.perf_counter() - t0) * 1000,
                "answer": text,
            }
        )
    print(f"{name} done", flush=True)
tag = "dry" if dry else "test"
for name, recs in results.items():
    with open(proc / f"answers_{tag}_{name}.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in recs)

cols = [
    "correct_cite", "cite_precision", "cite_retrieved", "false_refusal",
    "refusal_unanswerable", "balanced", "median_s", "p95_s",
]  # fmt: skip
rep += ["", "## Answering", "", "| setup | " + " | ".join(cols) + " |"]
rep += ["|---|" + "---|" * len(cols)]
for name, recs in results.items():
    s = score(recs)
    mark = " (chosen)" if name == F["answering"] else ""
    rep.append(f"| {name}{mark} | " + " | ".join(f"{s[c]:.2f}" for c in cols) + " |")


def correct(r):
    return float(
        not is_refusal(r["answer"]) and bool(set(parse_citations(r["answer"])) & set(r["gold"]))
    )


main = results[F["answering"]]
rep += [
    "",
    f"Chosen setup, 95% intervals: correct_cite {ci([correct(r) for r in main if r['gold']])}; "
    f"refusal on unanswerable {ci([is_refusal(r['answer']) for r in main if not r['gold']])}.",
    "",
    "Chosen minus others on correct citations (answerable, paired):",
    "",
]
for name in ("extractive_gate", *F["compare"]):
    d = [correct(a) - correct(b) for a, b in zip(main, results[name], strict=True) if a["gold"]]
    rep.append(f"- vs {name}: {ci(d)}")
refused = [r for r in main if r["gold"] and is_refusal(r["answer"])]
missed = sum(not set(r["gold"]) & set(r["retrieved"]) for r in refused)
rep += [
    "",
    f"False refusals: {len(refused)}, of which the right article was not retrieved: {missed}.",
]
out = "04_final_dryrun.md" if dry else "04_final_results.md"
(reports / out).write_text("\n".join(rep) + "\n", encoding="utf-8")
print("\n".join(rep))
