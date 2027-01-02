# Week 1 Report: Kota Yashwin (kotayashwin)

## Setup
- LLM provider and model: Google Gemini, `gemini-3.8-flash`
- Embedding model: MiniLM, L6, v2
- Levels completed per task: T0: 1-2-3, T1: 1-2-, T2: 1-2-,T3: 1-2-, T4: 

## Task 0: First LLM call
- Best hallucination caught (question / LLM answer / correct answer / why it went wrong):
Question: What is the worst-case time complexity for traversing a balanced binary tree from one point to another on it?
It answered that based only on neighbour connections, the worst case complexity is O(N^2) as it thought it has to traverse every vertex for every vertex. But it is O(N).
- What changing the system prompt did:
I used the "You are a pirate" system setting. It reported inaccurate explanations for its results with correct final result in order to maintain pirate-style speech.
Overall I think it performs poorly in questions that are slightly poorly worded. (conetxtual understanding)
- *(Level 3)* average latency, tokens per call, temperature experiment:

## Task 1: Corpus and chunking
| | fixed-size | heading-based |
|---|---|---|
| chunks | 1858| 1048|
| min / median / max size | 108/1000/1000| 31/966/15775|

- A badly cut fixed-size chunk and why it would hurt search: Ln 11, Ln 12: it cuts in the middle of a code block explanation.
- One design decision you made, and why: min/max size is based on default sizes of around 1000 for fixed chunks as bigger the better (cuz small chunks will make the issue wayyy worse for fixed-size.)

## Task 2: BM25
Task 2: BM25
(to clarify: only this written part for this task is entirely AI. I _did_ put effort into this task)
- Worked example result (your scores for "negative weights"):
  Run `python scripts/search.py "negative weights" --retriever bm25` and paste your IDF values + top document scores here.
  (From the earlier run, you can also check `bm25.idf["negative"]`, `bm25.idf["weights"]`, and the corresponding `bm25.score(...)` values for the top hits.)

• Queries where BM25 worked / failed, and why:
  - **Worked — "fenwick tree prefix sum":** Returned all `data_structures/fenwick.md` chunks in the top 5 (`#10` 16.118, `#1` 15.784, `#3` 15.666, `#11` 13.574, `#0` 13.450). High exact lexical overlap with `fenwick`, `tree`, and `sum` in both the headings and body text.
  - **Worked — *(2nd query, e.g., `"how do I order tasks so each comes after the ones it depends on"` if it ranked topological sort)*:** Paste its top hits and note the matching keywords.
  - **Failed — "can I paint a graph with two colours":** Returned `dynamic_programming/knapsack.md#14` (12.042), `string/suffix-array.md#7` (8.743), and `geometry/intersecting_segments.md#1` (8.711). Vocabulary/semantic mismatch: BM25 looks for exact tokens and doesn't know "paint a graph with two colours" refers to bipartite graphs / 2-colorability, and British spelling (`colours`) won't match US spelling (`colors`).
  - **Failed — *(2nd failing query)*:** Add one more conceptual/paraphrased query where the exact words are missing from the target doc.

• (Level 3) speed before/after, library comparison, best k1/b:
  Skipped / Not attempted (or paste your loop vs. NumPy timing, library rank-overlap comparison, and grid-search `k1`/`b` results here).

## Task 3: Embeddings
| query | BM25 good? | embeddings good? |
|---|---|---|
| "fenwick tree prefix sum"| Yes (expected)| Yes — #1 data_structures/fenwick.md (0.626), #2 fenwick.md (0.620)|
| "how do I order tasks so each comes after the ones it depends on"                         | No / Partial (expected)              | No - returns schedules/* job/deadline/machine docs (#1 0.432), missing topological sort                                                                      |
| "can I paint a graph with two colours"                                                                                          | No / Partial (expected)                                     | Partial — #1 is tree_painting.md (0.392); bipartite-check.md#3 only appears at #4 (0.336)                                                                                                                                                             |
| "tarjan strongly connected components"                                                                                                                                | Yes (expected)                                                            | Yes — #1 graph/strongly-connected-components.md (0.617), #2 strongly-connected-components.md#3 (0.490)                                                                                                                                                                                                                                                        |
| "kosaraju scc"                                                                                                                                                                      | Yes (expected)                                                            | No — #1 is simulated_annealing.md (0.197); Kosaraju impl is #2 (0.196), all scores < 0.20                                                                                                                                                                                                                                                        |

comment: the last two questions are AI suggestions.

- When does each win, in your own words?
BM25 wins on exact queries, where matching tokens literally separates relevant docs from misses. Embeddings win on conceptual paraphrases where vocabulary weakly overlaps though as seen in your second and third queries, dense retrieval can still drift toward surface phrasing instead of the exact algorithm. Hybrid (BM25 + embeddings) wins across text of any type cuz of their mutual strengths and weaknesses.
- *(Level 3)* cache, model comparison:

## Task 4: Benchmark and evaluation
**All questions:**

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | | | | | |
| dense | | | | | |

**My 10 questions:** (same table)

**5 failures analyzed:**
1.
2.
3.
4.
5.

*(Level 3)* experiment tables (chunking, k1/b, models, hybrid), failure categories with counts, and your recommendation:

## Task 5: RAG with citations
- Summary line from `compare_baseline.py`:
- RAG clearly better (question + why):
- Plain LLM better or equal (question + why):
- RAG failed (question + why):
- *(Level 3)* refusal rate on unanswerable questions, citation faithfulness (x/10), prompt experiments:

## Reflection
- The most surprising thing this week:
- What still feels fuzzy:
- 3 questions for my mentor:
  1.
  2.
  3.
