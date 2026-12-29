# Week 1 Report: Nisarga Shah (<github-username>)

> Copy this file to `reports/week1.md` and fill it in. Short and honest beats long and polished.
> Tables and numbers are great; "I'm not sure why" is a perfectly good answer if you explain what you tried.

## Setup
- LLM provider and model:
- Embedding model:
- Levels completed per task (e.g. T0: 1-2-3, T1: 1-2, ...):

## Task 0: First LLM call
- Best hallucination caught (question / LLM answer / correct answer / why it went wrong):
- What changing the system prompt did:
- *(Level 3)* average latency, tokens per call, temperature experiment:

## Task 1: Corpus and chunking
| | fixed-size | heading-based |
|---|---|---|
| chunks | | |
| min / median / max size | | |

- A badly cut fixed-size chunk and why it would hurt search:
  
- One design decision you made, and why:

## Task 2: BM25
- Worked example result (your scores for "negative weights"):
- 2 queries where it failed:

- 2 queries where it passed: 
  
- *(Level 3)* speed before/after, library comparison, best k1/b:

## Task 3: Embeddings
| query | BM25 good? | embeddings good? |
|---|---|---|
| | | |
| | | |
| | | |
| | | |

- When does each win, in your own words?:
  1)
  2)
  3)
  4)
  5)
- *(Level 3)* cache, model comparison:

## Task 4: Benchmark and evaluation
**All questions:**

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.0 | 0.20 | 0.30 | 0.30 | |
| dense | 0.30 | 0.50 | 0.60 | 0.70 | |

**My 10 questions:** 

1) Can I split students into two teams so that no two rivals end up on the same team?
   
| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 |  |  |  |  | |
| dense |  |  |  | | |

2) People climb an n-step staircase, each taking 1 or 2 steps at a time. How many people are needed to guarantee that at least two of them climbed in exactly the same way?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 |  |  |  |  | |
| dense |  |  |  | | |

3) I check whether two substrings are equal by comparing their polynomial values, letting the numbers overflow in unsigned long long. It passes small tests but gets Wrong Answer on a big one. Why, and how do I make it reliable?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 |  |  |  |  | |
| dense |  |  |  | | |

4) How can I quickly find the first row where the running total of free seats reaches x, when seats keep getting taken and freed?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 |  |  |  |  | |
| dense |  |  |  | | |

5) My function on integers 1 to 10^6 rises then falls, but each call is very slow; how do I find its peak with as few calls as possible, and why does my three-way split sometimes loop forever?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 |  |  |  |  | |
| dense |  |  |  | | |

6) At most how many diagonal-moving pieces fit on a 3×3 board with none attacking another, and in how many ways?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 |  |  |  |  | |
| dense |  |  |  | | |

7) Why does my calculator give 64 for 2^3^2 instead of 512, and what should I change?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 |  |  |  |  | |
| dense |  |  |  | | |

8) If I combine two priority trees by always descending into a coin-flip-chosen side, why doesn't that blow up in time?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 |  |  |  |  | |
| dense |  |  |  | | |

9) When packing a bag with a weight limit using a single dp row, why must the inner loop go from the limit downwards, and what goes wrong if it goes upwards?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 |  |  |  |  | |
| dense |  |  |  | | |

10) I already have one number whose k-th power leaves remainder a when divided by a prime p; how do I get every other such number, and how many exist?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 |  |  |  |  | |
| dense |  |  |  | | |

**5 failures analyzed:**

1. In Q1, dense returned game theory 3 times. "Two teams" and "rivals" sound like a game between two players. BM25 eturned treap, LCA and half-plane intersection. Words like "split", "two" and "same" occur often in those articles.

2. In Q2, dense returned Catalan numbers, fixed-length paths and lattice points. It matched the general meaning, "counting paths or ways". BM25 returned Gaussian elimination, tortoise and hare, and half-plane. It matched generic words like "steps", "least" and "time"

3. In Q4, dense returned matrix rank, union of segments and convex hull trick. "Rows" and "segments" pulled it towards it. The right answer is a small subsection inside a very long segment-tree chunk, and a long chunk's embedding averages many topics, which dilutes that part. BM25 returned Dinic, Hungarian and ternary search. "Free", "taken" and "quickly" match flow and assignment articles.

4. In Q7, dense returned big integers, binary exponentiation and Montgomery multiplication. The numbers and powers dominated the meaning, so it read the question as "computing powers" instead of "order of operators when parsing". BM25 returned balanced ternary, string hashing and Montgomery. The tokenizer drops ^, so only the numbers "64", "512", "2" and "3" remain, and those match number-heavy articles.

5. In Q5, BM25 returned algebra 3 times. "function" dragged it towards phi-function and z-function subtopics while "integers" drag it to big-integer. "10" and "6" are also responsible for the heavy number pull. There was no "maximum", "unimodal" or "ternary" to drag it towards the right article - num_methods--> ternary search.
  

*(Level 3)* experiment tables (chunking, k1/b, models, hybrid), failure categories with counts, and your recommendation:

## Task 5: RAG with citations
- Summary line from `compare_baseline.py`: 10 questions. RAG answers with at least one citation: 2/10. Answers citing a source that doesn't exist: 0/10. Answers saying 'not in my notes': 8/10.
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
