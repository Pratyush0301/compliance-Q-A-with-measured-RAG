"""Passage units, BM25, dense and hybrid search, re-ranking and article-level metrics."""

from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np
from rank_bm25 import BM25Okapi

ACT_NAMES = {
    "GDPR": "General Data Protection Regulation (GDPR)",
    "DORA": "Digital Operational Resilience Act (DORA)",
    "NIS2": "NIS2 cybersecurity directive",
    "AIA": "Artificial Intelligence Act",
}
STOP = set(
    "a an and are as at be been but by can do does for from has have how if in is it its may "
    "must of on or so such that the their them then there these they this to was what when "
    "where which who will with".split()
)


@dataclass(frozen=True)
class Passage:
    article_key: str  # "ACT:article"
    text: str


def header(chunk: dict) -> str:
    art = chunk["article"]
    name = art if art.startswith("annex") else f"Article {art}"
    return f"{ACT_NAMES.get(chunk['act'], chunk['act'])}, {name}: {chunk['title']}."


def windows(text: str, size: int, overlap: int) -> list[str]:
    """Split long text at word boundaries into overlapping windows of at most `size` characters."""
    words, out, cur, n = text.split(), [], [], 0
    for w in words:
        if cur and n + len(w) + 1 > size:
            out.append(" ".join(cur))
            keep, k = [], 0
            for x in reversed(cur):
                if k + len(x) + 1 > overlap:
                    break
                keep.insert(0, x)
                k += len(x) + 1
            cur, n = keep, k
        cur.append(w)
        n += len(w) + 1
    if cur:
        out.append(" ".join(cur))
    return out


def build_passages(chunks: list[dict], unit: str, size: int, overlap: int) -> list[Passage]:
    """unit: 'chunk' (as parsed), 'window' (long chunks split), 'article' (whole article, split)."""
    if unit == "article":
        grouped: dict[str, list] = {}
        for c in chunks:
            grouped.setdefault(f"{c['act']}:{c['article']}", []).append(c)
        items = [
            (k, header(cs[0]), " ".join([cs[0]["context"], *[c["text"] for c in cs]]).strip())
            for k, cs in grouped.items()
        ]
    else:
        items = [
            (f"{c['act']}:{c['article']}", header(c), f"{c['context']} {c['text']}".strip())
            for c in chunks
        ]
    out = []
    for key, head, body in items:
        parts = [body] if unit == "chunk" else windows(body, size, overlap)
        out += [Passage(key, f"{head} {p}") for p in parts]
    return out


def tokens(s: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", s.lower()) if t not in STOP]


class Index:
    def __init__(self, passages: list[Passage], embedder=None, query_prefix: str = ""):
        self.passages = passages
        self.bm25 = BM25Okapi([tokens(p.text) for p in passages])
        self.embedder, self.prefix = embedder, query_prefix
        self.vectors = None
        if embedder is not None:
            self.vectors = embedder.encode(
                [p.text for p in passages], normalize_embeddings=True, batch_size=64
            )

    def bm25_scores(self, query: str) -> np.ndarray:
        return np.asarray(self.bm25.get_scores(tokens(query)))

    def dense_scores(self, query: str) -> np.ndarray:
        q = self.embedder.encode([self.prefix + query], normalize_embeddings=True)[0]
        return self.vectors @ q


def order(scores: np.ndarray) -> np.ndarray:
    return np.argsort(-scores, kind="stable")


def rrf(rankings: list[np.ndarray], n: int, k: int = 60) -> np.ndarray:
    """Reciprocal rank fusion of several orderings of the same n items; returns scores."""
    s = np.zeros(n)
    for r in rankings:
        s[r] += 1.0 / (k + np.arange(1, len(r) + 1))
    return s


def search(index: Index, query: str, method: str, reranker=None, top: int = 30, rrf_k: int = 60):
    """Passages as [(passage index, score)], best first."""
    n = len(index.passages)
    if method == "bm25":
        s = index.bm25_scores(query)
    elif method == "dense":
        s = index.dense_scores(query)
    else:
        s = rrf([order(index.bm25_scores(query)), order(index.dense_scores(query))], n, rrf_k)
    idx = order(s)
    if method == "rerank":
        head = idx[:top]
        rs = np.asarray(reranker.predict([(query, index.passages[i].text) for i in head]))
        o = order(rs)
        return [(int(head[i]), float(rs[i])) for i in o]
    return [(int(i), float(s[i])) for i in idx]


def articles(index: Index, hits) -> list[str]:
    """Article keys in order of their best passage."""
    seen: dict[str, None] = {}
    for i, _ in hits:
        seen.setdefault(index.passages[i].article_key)
    return list(seen)


def recall_at(ranked: list[str], gold: list[str], k: int) -> float:
    return len(set(ranked[:k]) & set(gold)) / len(gold)


def reciprocal_rank(ranked: list[str], gold: list[str]) -> float:
    for i, key in enumerate(ranked, 1):
        if key in gold:
            return 1.0 / i
    return 0.0
