"""Grounded answering with a local model, citation parsing, refusals and scoring."""

from __future__ import annotations

import re

import numpy as np
import requests

from crag.retrieve import Index

REFUSAL = "NOT COVERED"

PROMPTS = {
    "basic": (
        "You answer questions about EU law using only the extracts given. Cite the label of every "
        "extract you rely on, for example [GDPR Art 33]. If the extracts do not answer the "
        f"question, reply exactly: {REFUSAL}"
    ),
    "strict": (
        "You answer questions about EU law using only the extracts given; never use other "
        "knowledge. First decide whether the extracts state the specific fact that is asked for. "
        "A related topic is not enough: if the specific fact is not stated, reply exactly "
        f"{REFUSAL} and nothing else. Otherwise answer in at most 80 words and cite the label of "
        "every extract you rely on, for example [GDPR Art 33]."
    ),
}

# Same instructions without a concrete example label, which the model was copying into answers.
for _name in ("basic", "strict"):
    PROMPTS[f"{_name}_neutral"] = PROMPTS[_name].replace(
        "for example [GDPR Art 33]",
        "copying the label exactly as it appears in square brackets before that extract",
    )

CITATION = re.compile(
    r"\b(GDPR|DORA|NIS2|AIA|AI Act)\s*,?\s*(?:Art(?:icle|\.)?\s*(\d+)|Annex\s+([IVXL]+))"
)


def label(article_key: str) -> str:
    act, art = article_key.split(":", 1)
    return f"[{act} {'Annex ' + art.split()[1] if art.startswith('annex') else 'Art ' + art}]"


def context_block(index: Index, hits, k: int) -> str:
    return "\n\n".join(
        f"{label(index.passages[i].article_key)} {index.passages[i].text}" for i, _ in hits[:k]
    )


def parse_citations(text: str) -> list[str]:
    """Article keys cited in an answer, in order, without repeats."""
    out: dict[str, None] = {}
    for act, art, annex in CITATION.findall(text):
        act = "AIA" if act == "AI Act" else act
        out.setdefault(f"{act}:{art}" if art else f"{act}:annex {annex}")
    return list(out)


def is_refusal(text: str) -> bool:
    """The answer opens with the refusal phrase (leading citation labels ignored). The words
    'not covered' inside a real answer do not count."""
    body = re.sub(r"\[[^\]]*\]", " ", text).lstrip(" \t\n*\"'.:-")
    return body.upper().startswith(REFUSAL)


def generate(cfg: dict, system: str, user: str, seed: int = 42) -> str:
    r = requests.post(
        cfg["url"],
        json={
            "model": cfg["model"],
            "stream": False,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "options": {
                "temperature": 0,
                "seed": seed,
                "num_ctx": cfg["num_ctx"],
                "num_predict": cfg["max_tokens"],
            },
        },
        timeout=600,
    )
    r.raise_for_status()
    return r.json()["message"]["content"].strip()


def extractive(index: Index, hits) -> str:
    """Baseline without a language model: quote the best passage and cite its article."""
    i = hits[0][0]
    return f"{index.passages[i].text[:400]} {label(index.passages[i].article_key)}"


def score(records: list[dict]) -> dict[str, float]:
    """records: gold (list, empty if unanswerable), answer, retrieved (article keys), ms."""
    ans = [r for r in records if r["gold"]]
    un = [r for r in records if not r["gold"]]
    given = [r for r in ans if not is_refusal(r["answer"])]
    cites = [(r, parse_citations(r["answer"])) for r in given]
    all_cited = [(r, c) for r, cs in cites for c in cs]
    ms = [r["ms"] for r in records]

    def mean(xs):
        return float(np.mean(xs)) if len(xs) else float("nan")

    out = {
        "false_refusal": mean([is_refusal(r["answer"]) for r in ans]),
        # a refused answerable question counts as no correct citation
        "correct_cite": mean(
            [
                not is_refusal(r["answer"])
                and bool(set(parse_citations(r["answer"])) & set(r["gold"]))
                for r in ans
            ]
        ),  # fmt: skip
        "gold_cited": mean(
            [
                0.0
                if is_refusal(r["answer"])
                else len(set(parse_citations(r["answer"])) & set(r["gold"])) / len(r["gold"])
                for r in ans
            ]
        ),  # fmt: skip
        "cite_precision": mean([c in r["gold"] for r, c in all_cited]),
        "cite_retrieved": mean([c in r["retrieved"] for r, c in all_cited]),
        "no_citation": mean([not c for _, c in cites]),
        "refusal_unanswerable": mean([is_refusal(r["answer"]) for r in un]),
        "median_s": float(np.median(ms)) / 1000,
        "p95_s": float(np.percentile(ms, 95)) / 1000,
    }
    out["balanced"] = (out["correct_cite"] + out["refusal_unanswerable"]) / 2
    return out


def best_gate(scores_answerable: list[float], scores_unanswerable: list[float]) -> float:
    """Threshold on the top retrieval score (refuse below it) with the best balanced accuracy."""
    values = sorted(scores_answerable + scores_unanswerable)
    cands = [(a + b) / 2 for a, b in zip(values, values[1:], strict=False)]

    def bal(t):
        return np.mean([s >= t for s in scores_answerable]) + np.mean(
            [s < t for s in scores_unanswerable]
        )

    return float(max(cands, key=bal))
