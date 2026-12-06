# Task 2: Keyword Search with BM25, from Scratch

**Time:** ~3 hours · **File:** `tutor/retrieval/bm25.py` · **Tests:** `pytest tests/week1 -k task2`

## What you're building, in plain words

A search engine that scores each chunk by **how well its words match the question**, following three common-sense rules:

1. **Rare words matter more** ("fenwick" tells you more than "array").
2. **Repeating a word helps, but less and less.**
3. **Long chunks don't win just by being long.**

The formula that does this is **BM25**. You'll write it with plain Python and NumPy, no search libraries. Big search engines used this formula for decades, and it is still a strong baseline that modern systems are compared against.

**Read first:** [Retrieval 101](../resources/retrieval_101.md), Part 3, especially the **worked example**. Do it on paper once; it makes the code obvious.
Optional: [Elastic: Practical BM25, Part 2](https://www.elastic.co/blog/practical-bm25-part-2-the-bm25-algorithm-and-its-variables).

---

## Level 1: Words and the simplest score

1. **`tokenize(text)`**: lowercase, keep runs of letters/digits, drop stopwords.
2. **`overlap_score(query_tokens, doc_tokens)`**: how many *distinct* query words appear in the doc.

```bash
pytest tests/week1 -k "task2 and level1"
```

3. Think (no code): with `overlap_score`, why would a 7,000-character chunk usually beat a 300-character one? Which of the three rules fixes that?

## Level 2: BM25

Implement the `BM25` class:
- **`fit(docs_tokens)`**: compute everything that doesn't depend on the question: number of docs, each doc's length, average length, word counts per doc, document frequency, IDF.
- **`_idf(df)`**: rule 1.
- **`score(query_tokens)`**: one score per document (rules 2 and 3).
- **`top_k(query_tokens, k)`**: the k best `(index, score)` pairs, best first.

The exact formula is in the class docstring. The tests compare your numbers against a slow, obvious version of the formula, so they must match to many decimal places.

```bash
pytest tests/week1 -k "task2 and level2"
```

Now try it on the real corpus:

```bash
python scripts/search.py "fenwick tree prefix sum" --retriever bm25
python scripts/search.py "how do I order tasks so each comes after the ones it depends on" --retriever bm25
python scripts/search.py "can I paint a graph with two colours" --retriever bm25
```

Write down: **which query worked well, which failed, and why** (look at which words matched). You'll compare these exact queries with embeddings in Task 3.

> 🆘 **Debugging tip:** test with the 3-document example from Retrieval 101. Your `score(["negative", "weights"])` should give about `[0.963, 1.039, 0.0]`.

## Level 3: Make it fast, then tune it

1. **Speed.** Time a search: `python -m timeit` or `time.perf_counter()` around `retriever.search(...)`. Your Level 2 version probably loops over every document in Python. Rewrite `score()` so the work per query word is done with NumPy arrays. Hint: in `fit()`, build an inverted index `{word: (doc_indices_array, tf_array)}` so you only touch documents that contain the word. Measure the speed-up. (The tests must still pass!)
2. **Check against a library.** `pip install rank-bm25` has `BM25Okapi`. Compare its top-5 results with yours on 5 queries. They will differ slightly. **Find out why** (hint: look at how it computes IDF for very common words). Which choice is more sensible?
3. **Tune k1 and b.** After Task 4 you'll have test questions. Come back and try k1 ∈ {0.9, 1.2, 1.5, 2.0} and b ∈ {0.3, 0.5, 0.75, 1.0}. Which combination gives the best Recall@5? Is the difference big, or within noise? (With ~100 questions, a difference of 0.01 is probably noise.)

---

## For your report ("Task 2")
- The worked example: your IDF and final scores (copy your hand calculation or the code output).
- 2 queries where BM25 did well and 2 where it failed, with the reason for each.
- *(Level 3)* speed before/after; the library comparison; your best k1/b and whether it's a real improvement.

## ⭐ Want more?
- **Stemming:** "colouring", "coloured", "colour" are different tokens. Try a simple stemmer (e.g. `nltk`'s PorterStemmer) inside `tokenize`. Does Recall@5 improve? What breaks?
- **Field boosting:** a query word in the *title* is probably worth more than one in the body. Try counting title words twice.

---
← [Task 1](task1_corpus_and_chunking.md) · Next → [Task 3: embeddings](task3_embeddings.md)
