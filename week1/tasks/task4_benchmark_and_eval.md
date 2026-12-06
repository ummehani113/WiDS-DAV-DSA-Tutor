# Task 4: Write Test Questions, then Measure

**Time:** ~3 hours · **Files:** `benchmark/concept_set/<you>.jsonl`, `tutor/eval/retrieval_metrics.py` · **Tests:** `pytest tests/week1 -k task4`

## What you're building, in plain words

So far you've judged search by eye: "this result looks right". That doesn't scale, and it fools us. Now we make it **measurable**:

1. Each of you writes **10 test questions**, like real student doubts, and notes which article truly answers each one. Together that's **100+ questions**: our shared **benchmark**.
2. You write the code that scores a search system on those questions.
3. You get a real results table: **BM25 vs embeddings**, with numbers.

**Why it matters:** this is what turns a project into research. In Week 4 every experiment (with vs without RAG, BM25 vs hybrid, small vs big model) is measured on this benchmark. **A good benchmark is worth more than a clever model.**

**Read first:** [Retrieval 101](../resources/retrieval_101.md), Part 5. Optional: [Weaviate: retrieval evaluation metrics](https://weaviate.io/blog/retrieval-evaluation-metrics).

---

## Level 1: Write your 10 questions

Create `benchmark/concept_set/<your-github-username>.jsonl`: one question per line, in this format (the full guide is in [benchmark/README.md](../../benchmark/README.md)):

```json
{"id": "yourname-01", "author": "yourname", "question": "How can I quickly check whether two people are in the same friend group when new friendships keep getting added?", "topic": "data structures", "difficulty": "easy", "gold_docs": ["data_structures/disjoint_set_union.md"], "reference_answer": "Use a Disjoint Set Union (union-find)..."}
```

Look at `benchmark/concept_set/mentors.jsonl` for 10 complete examples.

**Rules for good questions:**
- ✍️ **Write like a real student**, in your own words. Don't copy sentences from the articles. The validator checks this, because copied questions make search unrealistically easy (**leakage**).
- 🎯 **Mix them up:** at least 3 topics, at least 2 `easy`, 2 `medium` and 2 `hard`.
- 🔍 **Include at least 3 "no keyword" questions** that describe the problem *without* naming the algorithm (like the friend-group example). These test whether search understands meaning.
- 📄 **gold_docs** = every article that genuinely answers the question. Open them and **check**.
- 💬 **reference_answer** = a correct 1–3 sentence answer in your own words. We'll grade answers against it in Weeks 3–4.

Then validate, and fix every error:

```bash
python benchmark/validate.py concept_set/<your-github-username>.jsonl
```

**Submit them as a pull request** to the main course repo, with only your `.jsonl` file. Mentors review and merge. Once merged, `git pull` the main repo now and then to get everyone's questions.

Then implement **`hit_at_k`** in `tutor/eval/retrieval_metrics.py`:

```bash
pytest tests/week1 -k "task4 and level1"
```

## Level 2: Measure BM25 vs embeddings

1. Implement **`recall_at_k`**.

```bash
pytest tests/week1 -k "task4 and level2"
```

2. Run the evaluation:

```bash
python scripts/eval_retrieval.py                                         # everyone's questions
python scripts/eval_retrieval.py --only <your-github-username>.jsonl    # just yours
```

You get a table like this (numbers are made up):

| retriever | recall@1 | recall@3 | recall@5 | recall@10 |
|---|---|---|---|---|
| bm25 | 0.41 | 0.60 | 0.68 | 0.77 |
| dense | 0.45 | 0.66 | 0.73 | 0.85 |

...plus the questions each retriever **missed**. The full per-question details are saved in `outputs/retrieval_eval.json`.

3. **Error analysis: the most important part of this task.** Pick **5 misses** and, for each one, write down *why* it failed. Open the chunks it returned. Typical reasons:
   - the question uses different words from the article (synonyms, spelling)
   - the right info is in a chunk with a vague heading ("Implementation")
   - a similar but wrong topic won (e.g. Floyd-Warshall instead of Bellman-Ford)
   - the gold doc label was wrong or incomplete (yes, this happens, so fix your file!)

## Level 3: Go deeper

1. **MRR.** Implement **`reciprocal_rank`**. The table will now show an `mrr` column. Where do Recall@5 and MRR disagree, and what does that tell you?
2. **Experiments.** Measure each of these, with one table per experiment:
   - **Chunking:** fixed-size vs heading-based (from Task 1):
     ```bash
     python scripts/eval_retrieval.py --corpus data/corpus_fixed.jsonl
     ```
   - **BM25 tuning:** k1 and b (Task 2 Level 3).
   - **Embedding model:** MiniLM vs bge-small (Task 3 Level 3).
   - **Hybrid:** `--retrievers bm25 dense hybrid`
3. **Categorize the failures.** Go through *all* misses of your best retriever and count them per category (from Level 2). Which category is most common? Which fix (better chunking, hybrid, reranking...) would help most? This tells us what to build in Week 3.
4. **Is the difference real?** With ~100 questions, if hybrid gets 0.74 and dense gets 0.72, is hybrid really better? Count how many questions each one gets right that the other gets wrong. If it's 3 vs 1, that's not convincing. (Look up "bootstrap confidence interval" if you're curious.)

---

## For your report ("Task 4")
- Your results table (all questions) and, separately, the table on your own 10 questions.
- 5 analyzed failures.
- *(Level 3)* one table per experiment, your failure categories with counts, and your recommendation: **which retriever should the tutor use, and why?**

## ⭐ Want more?
- **Section-level evaluation:** article-level is coarse, since an article can have 15 chunks. Add a `gold_section` to your questions (some mentor examples have one) and write a stricter metric: did we retrieve the right *section*?
- **Difficulty breakdown:** is search worse on `hard` questions? On some topics?

---
← [Task 3](task3_embeddings.md) · Next → [Task 5: RAG with citations](task5_rag_with_citations.md)
