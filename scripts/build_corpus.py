"""Milestone 2: parse the four acts into chunks, check completeness, describe the corpus."""

import hashlib
import json
import re
import sys
from collections import Counter

import pandas as pd

from crag.config import load_config, resolve
from crag.corpus import completeness, cross_references, parse_act

cfg = load_config()
raw, out = resolve(cfg["paths"]["raw"]), resolve(cfg["paths"]["processed"])
out.mkdir(parents=True, exist_ok=True)
ch = cfg["chunking"]
numbers = {a: v["number"] for a, v in cfg["acts"].items()}
chunks, rows, problems = [], [], []

for act, meta in cfg["acts"].items():
    path = raw / f"{meta['celex']}.xhtml"
    cs = parse_act(path, act, ch["split_points_over"], ch["annex_piece_chars"])
    arts = {c.article for c in cs if not c.article.startswith("annex")}
    annexes = {c.article for c in cs if c.article.startswith("annex")}
    bad = completeness(path, cs)
    if len(arts) != meta["articles"] or bad:
        problems.append(
            f"{act}: {len(arts)} articles (expected {meta['articles']}), incomplete {bad}"
        )
    lens = pd.Series([len(c.context) + len(c.text) for c in cs])
    rows.append(
        {
            "act": act,
            "articles": len(arts),
            "annexes": len(annexes),
            "chunks": len(cs),
            "median chars": int(lens.median()),
            "p95 chars": int(lens.quantile(0.95)),
            "max chars": int(lens.max()),
            "over 2000 chars": int((lens > 2000).sum()),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()[:12],
        }
    )
    chunks += cs

ids = Counter(c.id for c in chunks)
dups = [i for i, n in ids.items() if n > 1]
if dups:
    problems.append(f"duplicate ids: {dups[:5]}")
with open(out / "chunks.jsonl", "w", encoding="utf-8") as f:
    for c in chunks:
        f.write(json.dumps(c.as_dict(), ensure_ascii=False) + "\n")

known = {(c.act, c.article) for c in chunks}
refs = Counter()
dangling = []
for c in chunks:
    for target, art in cross_references(c, numbers):
        if target == "external":
            refs[(c.act, "outside the corpus")] += 1
        else:
            refs[(c.act, "same act" if target == c.act else f"to {target}")] += 1
            if (target, art) not in known:
                dangling.append(f"{c.id} -> {target} {art}")

amending = sorted(
    {
        f"{c.act} {c.article}"
        for c in chunks
        if re.match(r"Amendments? (to|of) (Regulation|Directive)", c.title)
    }
)
cols = list(rows[0])
table = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
table += ["| " + " | ".join(str(r[k]) for k in cols) + " |" for r in rows]
status = "every article and annex is covered by its chunks" if not problems else problems
report = [
    "# Corpus",
    "",
    "English Official Journal versions from the Publications Office. Recitals are excluded "
    "(explanatory, not obligations); later corrigenda and amendments are not applied.",
    "",
    *table,
    "",
    f"Completeness: {status}. Total chunks: {len(chunks)}.",
    "",
    "## Cross-references (count of 'Article n' mentions)",
    "",
    *[f"- {a} -> {t}: {n}" for (a, t), n in sorted(refs.items())],
    "",
    f"References to article numbers that do not exist in the target act: {len(dangling)}"
    + (f" (first few: {dangling[:5]})" if dangling else "")
    + ". These come from lists such as 'Article 55 or 56 of Regulation ...' and from amending "
    "text, which the pattern cannot attribute; the reference counts are approximate.",
    "",
    f"## Amending articles (not used as question targets): {len(amending)}",
    "",
    ", ".join(amending),
    "",
]
(resolve(cfg["paths"]["reports"]) / "01_corpus.md").write_text("\n".join(report), encoding="utf-8")
print("\n".join(report))
sys.exit(1 if problems else 0)
