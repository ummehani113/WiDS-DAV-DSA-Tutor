# Task 3: Meaning Search with Embeddings

**Time:** ~3 hours · **File:** `tutor/retrieval/dense.py` · **Tests:** `pytest tests/week1 -k task3`

## What you're building, in plain words

BM25 fails when the student uses different words from the notes ("paint with two colours" vs "bipartite"). Now we search by **meaning**:

1. A small AI model turns every chunk into a list of 384 numbers, its **embedding**. Similar meaning gives similar numbers.
2. When a question comes in, we turn it into numbers too.
3. We return the chunks whose numbers are **closest** to the question's.

We use the model `all-MiniLM-L6-v2` from the Sentence-Transformers library. It's ~90 MB and runs fine on a laptop CPU. You don't train it; you *use* it. (Training models comes later in the course.)

**Read first:** [Retrieval 101](../resources/retrieval_101.md), Part 4.
Optional: [The Illustrated Word2vec](https://jalammar.github.io/illustrated-word2vec/), [Sentence Transformers quickstart](https://sbert.net/docs/quickstart.html).

---

## Level 1: Play with embeddings, then measure closeness

1. **Play first.** In Python:

```python
from sentence_transformers import SentenceTransformer
m = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
v = m.encode(["Dijkstra's algorithm", "shortest route when roads have costs", "segment tree"])
print(v.shape)      # (3, 384): 3 texts, 384 numbers each
print(v[0][:5])     # the first 5 numbers of the first text
```

2. Implement **`cosine_similarity(a, b)`** and **`normalize_rows(matrix)`**.

```bash
pytest tests/week1 -k "task3 and level1"
```

3. Use your `cosine_similarity` on the three vectors above. Is "shortest route when roads have costs" closer to "Dijkstra's algorithm" than to "segment tree"? Try 3 pairs of your own, including one that *should* be similar but uses no common words.

## Level 2: The dense retriever

Implement in `DenseRetriever`:
- **`build()`**: embed every chunk's `index_text()` and normalize the rows.
- **`search(query, k)`**: embed the question, compute all similarities with **one** matrix multiplication (`self.matrix @ q`), and return the top k.

```bash
pytest tests/week1 -k "task3 and level2"
```

Now run the **same three queries** you tried with BM25 in Task 2:

```bash
python scripts/search.py "fenwick tree prefix sum" --retriever dense
python scripts/search.py "how do I order tasks so each comes after the ones it depends on" --retriever dense
python scripts/search.py "can I paint a graph with two colours" --retriever dense
```

The first run embeds the whole corpus (~1,100 chunks), which takes a few minutes on a laptop. Make a small table: for each query, did BM25 or embeddings do better?

> 🆘 **Stuck?** If results look random, check you normalized **both** the chunk matrix **and** the query vector. If it's slow on *every* query, you're probably re-embedding the corpus each time instead of once in `build()`.

## Level 3: Caching, better models, and a first hybrid

1. **Cache the embeddings.** Re-embedding 1,100 chunks every run is wasteful. Make `build()` save the matrix with `np.save` and load it next time. `_cache_path()` gives you a file name that changes automatically if the model or the chunks change. (Why is that important?)
2. **Try a stronger model.** In `.env`, set:

```
EMBED_MODEL=BAAI/bge-small-en-v1.5
EMBED_QUERY_PREFIX="Represent this sentence for searching relevant passages: "
```

(Keep the quotes: they preserve the space at the end.) Some models are trained with a special prefix on *questions* (but not on documents), and leaving it out makes them worse. After Task 4, measure both models. Is the bigger leaderboard score on [MTEB](https://huggingface.co/spaces/mteb/leaderboard) a real improvement on *our* questions?

3. **Hybrid search with RRF.** Implement **`reciprocal_rank_fusion(rankings)`**: merge BM25's and the embedding model's ranked lists by giving each item `1 / (60 + rank)` points from each list. `HybridRetriever` (already written) uses your function.

```bash
pytest tests/week1 -k task3
python scripts/search.py "can I paint a graph with two colours" --retriever hybrid
```

Why might ranks be better to combine than raw scores? (Hint: compare the ranges of BM25 scores and cosine similarities.)

---

## For your report ("Task 3")
- Your BM25 vs embeddings table for the 3 queries, plus 2 of your own.
- In your own words: **when does each one win, and why?**
- *(Level 3)* cache speed-up; MiniLM vs bge-small; hybrid vs both (numbers come in Task 4).

## ⭐ Want more?
- **Visualize the corpus:** reduce the chunk embeddings to 2D with PCA (`sklearn.decomposition.PCA`) and plot them, coloured by topic (`chunk.metadata["topic"]`). Do graph chunks cluster together? DP? Strings?
- **Find near-duplicates:** which two chunks in the corpus are most similar to each other? Is it a real duplicate?

---
← [Task 2](task2_bm25.md) · Next → [Task 4: benchmark and evaluation](task4_benchmark_and_eval.md)
