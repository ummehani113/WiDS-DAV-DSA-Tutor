"""Task 2: BM25 from scratch."""
import math

import numpy as np
import pytest

from tutor.retrieval.bm25 import BM25, overlap_score, tokenize

DOCS = [
    "dijkstra finds shortest paths with non negative weights",
    "bellman ford handles negative weights and detects negative cycles",
    "a fenwick tree answers prefix sums",
    "segment tree answers range sums and range minimum queries quickly",
]
TOK = [d.split() for d in DOCS]


def reference_bm25(query, docs, k1=1.5, b=0.75):
    """A slow, obvious version of the formula, used to check yours."""
    N = len(docs)
    avgdl = sum(len(d) for d in docs) / N
    out = []
    for d in docs:
        s = 0.0
        for t in query:
            df = sum(1 for x in docs if t in x)
            if df == 0:
                continue
            idf = math.log(1 + (N - df + 0.5) / (df + 0.5))
            tf = d.count(t)
            s += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len(d) / avgdl))
        out.append(s)
    return np.array(out)


# ---------------- Level 1 ----------------
def test_level1_tokenize():
    assert tokenize("What is the Fenwick tree? O(log n)!") == ["fenwick", "tree", "o", "log", "n"]
    assert tokenize("") == []


def test_level1_overlap_score():
    assert overlap_score(["fenwick", "tree", "tree"], ["a", "fenwick", "tree"]) == 2
    assert overlap_score(["dp"], ["graph"]) == 0


# ---------------- Level 2 ----------------
def test_level2_idf_rare_words_matter_more():
    bm = BM25().fit(TOK)
    assert bm.idf["fenwick"] > bm.idf["tree"] > 0
    assert bm.df["negative"] == 2  # appears in 2 docs (twice in one of them, counts once)


@pytest.mark.parametrize("query", [["negative", "weights"], ["range", "sums", "tree"],
                                   ["fenwick"], ["unknownword"], ["negative", "negative"]])
def test_level2_scores_match_formula(query):
    bm = BM25().fit(TOK)
    assert np.allclose(bm.score(query), reference_bm25(query, TOK))


def test_level2_other_k1_b():
    bm = BM25(k1=0.9, b=0.4).fit(TOK)
    q = ["range", "negative", "tree"]
    assert np.allclose(bm.score(q), reference_bm25(q, TOK, k1=0.9, b=0.4))


def test_level2_top_k_order():
    bm = BM25().fit(TOK)
    top = bm.top_k(["negative", "cycles"], k=2)
    assert top[0][0] == 1 and len(top) == 2
    assert top[0][1] >= top[1][1]


# ---------------- Level 3 ----------------
def test_level3_saturation_and_length_effects():
    """Rule 2 and rule 3, checked directly."""
    docs = [["dp"] * 1 + ["x"] * 9, ["dp"] * 5 + ["x"] * 5, ["dp"] * 10]
    s = BM25().fit(docs).score(["dp"])
    assert s[0] < s[1] < s[2]
    assert (s[2] - s[1]) < (s[1] - s[0]) * 5 / 4, "more repeats should help less and less"
    long_doc = [["dp", "x"], ["dp"] + ["x"] * 30]
    s = BM25(b=0.75).fit(long_doc).score(["dp"])
    assert s[0] > s[1], "same tf, the shorter document should win"
    s = BM25(b=0.0).fit(long_doc).score(["dp"])
    assert np.isclose(s[0], s[1]), "with b=0, length should not matter"
