"""Task 3: embeddings. Uses a tiny fake encoder, so no model download is needed."""
import numpy as np

from tutor.retrieval.chunker import Chunk
from tutor.retrieval.dense import (DenseRetriever, cosine_similarity, normalize_rows,
                                   reciprocal_rank_fusion)

VOCAB = ["graph", "path", "shortest", "tree", "sum", "range", "dp", "knapsack"]


class FakeEncoder:
    """'Embeds' text by counting vocabulary words. Real models are much smarter."""
    model_name = "fake"

    def encode(self, texts, **kwargs):
        return np.array([[t.lower().count(w) for w in VOCAB] for t in texts], dtype=float)


def make_chunks():
    texts = ["shortest path in a graph", "range sum with a tree", "knapsack dp", "graph tree"]
    return [Chunk(id=f"d{i}#0", doc=f"d{i}.md", title=f"T{i}", section="", text=t)
            for i, t in enumerate(texts)]


# ---------------- Level 1 ----------------
def test_level1_cosine():
    assert np.isclose(cosine_similarity(np.array([1.0, 0]), np.array([5.0, 0])), 1.0)
    assert np.isclose(cosine_similarity(np.array([1.0, 0]), np.array([0, 2.0])), 0.0)
    assert np.isclose(cosine_similarity(np.array([1.0, 1]), np.array([-1.0, -1])), -1.0)
    assert cosine_similarity(np.zeros(3), np.ones(3)) == 0.0


def test_level1_normalize_rows():
    m = normalize_rows(np.array([[3.0, 4.0], [0.0, 0.0], [0.0, 2.0]]))
    assert np.allclose(m, [[0.6, 0.8], [0, 0], [0, 1]])


# ---------------- Level 2 ----------------
def test_level2_build_matrix_is_normalized():
    r = DenseRetriever(make_chunks(), FakeEncoder())
    assert r.matrix.shape == (4, len(VOCAB))
    assert np.allclose(np.linalg.norm(r.matrix, axis=1), 1.0)


def test_level2_search_best_first():
    r = DenseRetriever(make_chunks(), FakeEncoder())
    results = r.search("shortest path graph", k=2)
    assert [c.id for c, _ in results] == ["d0#0", "d3#0"]
    assert results[0][1] >= results[1][1]
    assert len(r.search("dp", k=10)) == 4  # k bigger than the corpus is fine


def test_level2_query_prefix_is_used():
    seen = []

    class Spy(FakeEncoder):
        def encode(self, texts, **kw):
            seen.extend(texts)
            return super().encode(texts)

    r = DenseRetriever(make_chunks(), Spy(), query_prefix="query: ")
    r.search("tree", k=1)
    assert seen[-1] == "query: tree"


# ---------------- Level 3 ----------------
def test_level3_cache(tmp_path):
    calls = []

    class Counting(FakeEncoder):
        def encode(self, texts, **kw):
            calls.append(len(texts))
            return super().encode(texts)

    DenseRetriever(make_chunks(), Counting(), cache_dir=tmp_path)
    DenseRetriever(make_chunks(), Counting(), cache_dir=tmp_path)
    assert calls == [4], "the second build should load from the cache, not re-embed"


def test_level3_rrf():
    fused = reciprocal_rank_fusion([["a", "b", "c"], ["b", "c", "d"]], k=60)
    ids = [i for i, _ in fused]
    assert ids[:2] == ["b", "c"] and set(ids) == {"a", "b", "c", "d"}
    assert np.isclose(dict(fused)["b"], 1 / 62 + 1 / 61)
