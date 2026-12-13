import numpy as np

from crag.retrieve import (
    Index,
    articles,
    build_passages,
    recall_at,
    reciprocal_rank,
    rrf,
    search,
    windows,
)


def chunk(art, text, part="1", act="GDPR"):
    return {"act": act, "article": art, "part": part, "title": "T", "text": text, "context": ""}


def test_windows_cover_every_word_with_overlap():
    text = " ".join(f"w{i}" for i in range(200))
    parts = windows(text, 100, 20)
    assert all(len(p) <= 100 for p in parts)
    assert set(" ".join(parts).split()) == set(text.split())
    assert parts[0].split()[-1] in parts[1].split()


def test_article_unit_joins_chunks_of_one_article():
    cs = [chunk("1", "alpha"), chunk("1", "beta", "2"), chunk("2", "gamma")]
    ps = build_passages(cs, "article", 1000, 100)
    assert [p.article_key for p in ps] == ["GDPR:1", "GDPR:2"]
    assert "alpha beta" in ps[0].text


def test_bm25_search_ranks_matching_article_first():
    cs = [chunk("1", "fishing quotas and boats"), chunk("2", "breach notification deadline"),
          chunk("3", "cookies and banners")]  # fmt: skip
    index = Index(build_passages(cs, "chunk", 1000, 100))
    assert articles(index, search(index, "notification of a breach", "bm25"))[0] == "GDPR:2"


def test_metrics_and_fusion():
    ranked = ["a", "b", "c"]
    assert recall_at(ranked, ["b", "z"], 2) == 0.5
    assert reciprocal_rank(ranked, ["c"]) == 1 / 3
    s = rrf([np.array([0, 1, 2]), np.array([1, 0, 2])], 3, k=1)
    assert s[0] == s[1] > s[2]
