"""Write a sample of dev answers for a manual faithfulness check: reports/03_review_sample.md."""

import json
import random
import sys

from crag.answer import is_refusal
from crag.config import load_config, resolve

cfg = load_config()
name = sys.argv[1] if len(sys.argv) > 1 else "basic_neutral_k5"
proc = resolve(cfg["paths"]["processed"])
questions = {
    q["id"]: q
    for q in map(json.loads, resolve("eval/questions.jsonl").read_text("utf-8").splitlines())
}
recs = [json.loads(x) for x in (proc / f"answers_dev_{name}.jsonl").read_text("utf-8").splitlines()]
given = [r for r in recs if not is_refusal(r["answer"])]
sample = random.Random(cfg["seed"]).sample(given, 20)
out = [
    f"# Manual check of 20 answers ({name}, development questions)",
    "",
    "For each: is every statement supported by the cited article? Mark yes / partly / no.",
    "",
]
for r in sorted(sample, key=lambda r: r["id"]):
    gold = ", ".join(r["gold"]) or "none (should be refused)"
    out += [f"## {r['id']}: {questions[r['id']]['question']}", "", r["answer"], ""]
    out += [f"Gold: {gold}", "", "Supported: ____", ""]
(resolve(cfg["paths"]["reports"]) / "03_review_sample.md").write_text("\n".join(out), "utf-8")
print("written", len(sample))
