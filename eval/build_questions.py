"""Turn the two source lists into questions.jsonl with a fixed, stratified dev/test split.

Every answerable question carries an evidence phrase that must occur in each gold article; the
script fails if one does not.
"""

import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
CHUNKS = HERE.parent / "data" / "processed" / "chunks.jsonl"


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("’", "'").replace("‘", "'")).lower()


def lines(name: str):
    for line in (HERE / name).read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            yield line.strip()


def main() -> None:
    articles: dict[str, str] = {}
    for raw in CHUNKS.read_text(encoding="utf-8").splitlines():
        c = json.loads(raw)
        key = f"{c['act']}:{c['article']}"
        articles[key] = articles.get(key, c["context"]) + " " + c["text"]
    rows, problems = [], []
    for line in lines("answerable.txt"):
        question, spec = line.split("|")
        gold = []
        for item in spec.split(";"):
            key, evidence = item.split("=")
            if key not in articles:
                problems.append(f"no such article {key}: {question}")
            elif norm(evidence) not in norm(articles[key]):
                problems.append(f"evidence '{evidence}' not in {key}")
            gold.append(key)
        acts = sorted({g.split(":")[0] for g in gold})
        rows.append({"question": question, "gold": gold, "stratum": "+".join(acts)})
    rows += [{"question": q, "gold": [], "stratum": "none"} for q in lines("unanswerable.txt")]
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    rng = random.Random(42)
    by_stratum: dict[str, list] = {}
    for r in rows:
        by_stratum.setdefault(r["stratum"], []).append(r)
    turn = 0  # alternate across strata so that small strata do not all land on one side
    for name in sorted(by_stratum):
        group = by_stratum[name]
        rng.shuffle(group)
        for r in group:
            r["split"] = "dev" if turn % 2 == 0 else "test"
            turn += 1
    for i, r in enumerate(rows, 1):
        r["id"] = f"q{i:03d}"
    with open(HERE / "questions.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    n_un = sum(not r["gold"] for r in rows)
    n_dev = sum(r["split"] == "dev" for r in rows)
    print(
        f"{len(rows)} questions: {len(rows) - n_un} answerable, {n_un} unanswerable; "
        f"dev {n_dev}, test {len(rows) - n_dev}"
    )


if __name__ == "__main__":
    main()
