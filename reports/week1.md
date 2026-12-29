# Week 1 Report: Nisarga Shah (nisarga166)

> Copy this file to `reports/week1.md` and fill it in. Short and honest beats long and polished.
> Tables and numbers are great; "I'm not sure why" is a perfectly good answer if you explain what you tried.

## Setup
- LLM provider and model: Google Gemini, gemini-3.5-flash-lite
- Embedding model: sentence-transformers/all-MiniLM-L6-v2
- Levels completed per task (e.g. T0: 1-2-3, T1: 1-2, ...): T0: 1-2, T1: 1-2, T2: 1-2, T3: 1-2, T4: 1-2, T5: 1-2

## Task 0: First LLM call
- Best hallucination caught (question / LLM answer / correct answer / why it went wrong):

  The model answered all questions correctly so I tried a more niche question.

  **Question:** Explain the Reversal Curve algorithm from CP-Algorithms, give its time complexity, and say when it beats a segment tree.

  **LLM answer:**

Welcome! Let's break down the **Reversal Curve** algorithm (commonly known in competitive programming for maintaining a sequence with range reversals and range queries using a balanced BST, often implemented as a **Treap**).

---

1. What is the Reversal Curve Algorithm?

In competitive programming, problems often ask you to maintain an array $A$ of size $N$ subject to two types of operations:
1. **Range Reversal:** Reverse a subsegment $A[L \dots R]$.
2. **Range Query:** Query some property (like sum, minimum, or gcd) over a subsegment $A[L \dots R]$.

If you only had range updates and queries without reversals, a **Segment Tree with Lazy Propagation** would be your go-to tool. However, a standard segment tree *cannot* efficiently handle range reversals because reversing a segment fundamentally alters the adjacency of elements in a way that standard lazy tags can't track.

The **Reversal Curve** technique solves this by using an **Implicit Treap** (a randomized binary search tree where nodes are ordered by their position in the implicit array).

* **The Lazy Propagation Trick:** Each node in the Treap maintains a boolean flag, `rev`, indicating whether the subtree rooted at this node needs its children to be swapped.
* **Pushing the Reversal:** Before accessing or modifying any child of a node, we check if `rev` is true. If it is, we swap its left and right children and pass the `rev` flag down to them. This is identical to lazy propagation in a segment tree, but performed on a tree structure.
* **Splitting and Merging:** To reverse the range $A[L \dots R]$, we `split` the Treap into three parts: elements before $L$, elements from $L$ to $R$, and elements after $R$. We then toggle the `rev` flag on the root of the middle treap, and `merge` all three parts back together.

---

2. Time Complexity

Because it relies on a Treap (which maintains logarithmic height with high probability):

* **Split / Merge:** $O(\log N)$ expected time.
* **Range Reversal:** $O(\log N)$ expected time (we just split twice, toggle a flag, and merge).
* **Range Query:** $O(\log N)$ expected time (split to isolate the range, read the aggregate value from the root of that subtree, and merge back).
* **Space Complexity:** $O(N)$ to store the nodes.

---

3. When Does it Beat a Segment Tree?

A Segment Tree runs in $O(\log N)$ time for both updates and queries, so why use a Treap?

The Reversal Curve algorithm (Implicit Treap) beats a Segment Tree in **two specific scenarios**:

* A. When the problem requires *structural modifications* (Cuts and Splices)
  
Segment trees require a **fixed** array size and static indexing. They cannot handle operations that change the length or order of the array dynamically, such as:

* **"Cut the subarray from $L$ to $R$ and paste it to the front."**
* **"Delete elements at indices $L$ to $R$ and insert them elsewhere."**

A Treap can handle cuts, pastes, insertions, deletions, and reversals all in $O(\log N)$ time using the exact same `split` and `merge` primitives. A Segment Tree simply cannot do this.

* B. When operating on a Multiset / Dynamic Sequence
  
If the problem asks you to maintain a sequence where elements are dynamically inserted or deleted (e.g., Problem: *"Maintain a list of numbers, insert $X$ after the $k$-th element, and reverse subsegments"*), the Segment Tree fails because its structure is tied to fixed array indices. The Treap handles dynamic index shifts naturally.

Summary
* Use a **Segment Tree** if you only have range updates (like additions or multiplication) and range queries on a **fixed-size** array. It has smaller constant factors and is easier to code.
* Use the **Reversal Curve (Implicit Treap)** if the problem explicitly asks for **range reversals**, **cyclic shifts**, or **cut-

  **Correct answer:** No such algorithm exists in CP-Algorithms or in standard textbooks.

  **Why it went wrong:** The model invented the name and mapped it onto a real technique (implicit treap with lazy reversal, CP-Algorithms, Treap page) instead of saying it didn't recognise the term. 
This is because the model predicts likely-sounding text. For each step it looks at everything so far, picks a likely next token, adds it, and repeats. The model is not lying. It doesn't know it's wrong, because it never checked anything.

- What changing the system prompt did:

  For the first prompt: it gave the answer in 5 sentences and used a small example. It did not include any code or terms that a first year student would not understand. Furthermore, if it would have, it would not have fit in the sentence limit. 

  For the second prompt: it gave the answer in a pirate-style language and explained in terms of pirate-familiar terms. Again it did not introduce any code, but it did use some formal terms.

- *(Level 3)* average latency, tokens per call, temperature experiment:

## Task 1: Corpus and chunking
| | fixed-size | heading-based |
|---|---|---|
| chunks | 1887 | 1048 |
| min / median / max size | 5 / 1000 / 1000 | 31 / 966 / 15775 |

- A badly cut fixed-size chunk and why it would hurt search:
  Dijkstra Algorithm chunk: contains the `# Dijkstra Algorithm` title line, the intro, the `## Algorithm` heading and its first lines, and ends mid-sentence at "Let's create an array $d[]$ where for each vertex $v".
  Why it hurts: the definition of $d[]$ (the core idea) is split across two chunks, so neither chunk has the full explanation. The next chunk also starts mid-sentence without the title "Dijkstra", so a search for that part can't tell it belongs to Dijkstra.
- One design decision you made, and why: Added "Practise Problems" to the noise headings because that's a noise section containing links which was previously not omitted and it gave a very high score in the knapsack query.

## Task 2: BM25
- Worked example result (your scores for "negative weights"):
  ```
  D1 length part:  1.441350710900474
  D2 length part:  1.7968009478672986
  D1 negative word part:  1.0240232953166708
  D2 negative word part:  1.3168981120299579
  D1 weights word part:  1.0240232953166708
  D2 weights word part:  0.8938784155899174
  D1 score:  0.962589330462026
  D2 score:  1.0390729914326267
  D2 wins
  ```
- 2 queries where it failed:
  1) "how do I order tasks so each comes after the ones it depends on": top 5 were suffix array, intersecting segments, scheduling on two machines, parallel binary search, point location.
     Why: the query has no keyword like "topological", "DAG" or "sort". BM25 only matches exact words, and common words like "order", "each" and "after" appear in many articles.
  2) "fastest way to find the cheapest route between two cities": top 5 were bridges, Prim's MST, convex hull trick (x2), Floyd-Warshall (#5); no Dijkstra.
     Why: the query has no "Dijkstra" or "shortest path". "Cheapest", "two" and "cities" match other articles (MST, convex hull trick has a cities and fuel-cost problem).

- 2 queries where it passed: 
  1) "fenwick tree prefix sum": all top 5 from the Fenwick Tree article.
     Why: "fenwick" is a rare word (high idf) that appears almost only in that article.
  2) "dijkstra shortest path priority queue": all top 5 from the Dijkstra articles.
     Why: "dijkstra" is a rare word (high idf), and "priority queue" and "shortest path" also appear in those chunks.

- *(Level 3)* speed before/after, library comparison, best k1/b:

## Task 3: Embeddings
| query | BM25 good? | embeddings good? |
|---|---|---|
| fenwick tree prefix sum | yes | yes |
| how do I order tasks so each comes after the ones it depends on | no | no |
| can I paint a graph with two colours | partly (bipartite check at #2) | partly (bipartite check at #4, practice problems chunk) |
| dijkstra shortest path priority queue | yes | yes |
| fastest way to find the cheapest route between two cities | no | no |

- When does each win, in your own words?:
  1) fenwick tree prefix sum: both win. BM25 matches the rare word "fenwick"; dense matches the meaning.
  2) order tasks: both fail. BM25 has no matching keyword. Dense matched the meaning "jobs and order" and returned scheduling articles (all 5), not topological sort.
  3) paint a graph with two colours: both partly. Both put tree painting at #1 because of "paint". BM25 found the bipartite intro at #2 through "graph" and "two"; dense found only the bipartite practice-problems chunk at #4.
  4) dijkstra shortest path priority queue: both win, because the query uses the exact words in those articles.
  5) cheapest route between two cities: both fail. BM25 matched words in the wrong articles; dense matched the meaning "cities and cost" (convex hull trick fuel problem at #1, min-cost flow, TSP) and missed Dijkstra.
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
| bm25 | 0.0 | 0.0 | 0.0 | 0.0 | |
| dense | 0.0 | 0.0 | 0.0 | 1.0 | |

2) People climb an n-step staircase, each taking 1 or 2 steps at a time. How many people are needed to guarantee that at least two of them climbed in exactly the same way?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.0 | 0.0 | 0.0 | 0.0 | |
| dense | 0.0 | 0.0 | 0.0 | 0.0 | |

3) I check whether two substrings are equal by comparing their polynomial values, letting the numbers overflow in unsigned long long. It passes small tests but gets Wrong Answer on a big one. Why, and how do I make it reliable?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.0 | 1.0 | 1.0 | 1.0 | |
| dense | 0.0 | 1.0 | 1.0 | 1.0 | |

4) How can I quickly find the first row where the running total of free seats reaches x, when seats keep getting taken and freed?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.0 | 0.0 | 0.0 | 0.0 | |
| dense | 0.0 | 0.0 | 0.0 | 0.0 | |

5) My function on integers 1 to 10^6 rises then falls, but each call is very slow; how do I find its peak with as few calls as possible, and why does my three-way split sometimes loop forever?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.0 | 0.0 | 0.0 | 0.0 | |
| dense | 0.0 | 1.0 | 1.0 | 1.0 | |

6) At most how many diagonal-moving pieces fit on a 3×3 board with none attacking another, and in how many ways?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.0 | 1.0 | 1.0 | 1.0 | |
| dense | 1.0 | 1.0 | 1.0 | 1.0 | |

7) Why does my calculator give 64 for 2^3^2 instead of 512, and what should I change?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.0 | 0.0 | 0.0 | 0.0 | |
| dense | 0.0 | 0.0 | 0.0 | 0.0 | |

8) If I combine two priority trees by always descending into a coin-flip-chosen side, why doesn't that blow up in time?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.0 | 0.0 | 0.0 | 0.0 | |
| dense | 0.0 | 0.0 | 1.0 | 1.0 | |

9) When packing a bag with a weight limit using a single dp row, why must the inner loop go from the limit downwards, and what goes wrong if it goes upwards?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.0 | 0.0 | 1.0 | 1.0 | |
| dense | 1.0 | 1.0 | 1.0 | 1.0 | |

10) I already have one number whose k-th power leaves remainder a when divided by a prime p; how do I get every other such number, and how many exist?

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.0 | 0.0 | 0.0 | 0.0 | |
| dense | 1.0 | 1.0 | 1.0 | 1.0 | |

**5 failures analyzed:**

1. In Q1, dense returned game theory 3 times. "Two teams" and "rivals" sound like a game between two players. BM25 returned treap, LCA and half-plane intersection. Words like "split", "two" and "same" occur often in those articles.

2. In Q2, dense returned Catalan numbers, fixed-length paths and lattice points. It matched the general meaning, "counting paths or ways". BM25 returned Gaussian elimination, tortoise and hare, and half-plane. It matched generic words like "steps", "least" and "time"

3. In Q4, dense returned matrix rank, union of segments and convex hull trick. "Rows" and "segments" pulled it towards it. The right answer is a small subsection inside a very long segment-tree chunk, and a long chunk's embedding averages many topics, which dilutes that part. BM25 returned Dinic, Hungarian and ternary search. "Free", "taken" and "quickly" match flow and assignment articles.

4. In Q7, dense returned big integers, binary exponentiation and Montgomery multiplication. The numbers and powers dominated the meaning, so it read the question as "computing powers" instead of "order of operators when parsing". BM25 returned balanced ternary, string hashing and Montgomery. The tokenizer drops ^, so only the numbers "64", "512", "2" and "3" remain, and those match number-heavy articles.

5. In Q5, BM25 returned algebra 3 times. "function" dragged it towards phi-function and z-function subtopics while "integers" drag it to big-integer. "10" and "6" are also responsible for the heavy number pull. There was no "maximum", "unimodal" or "ternary" to drag it towards the right article - num_methods--> ternary search.
  

*(Level 3)* experiment tables (chunking, k1/b, models, hybrid), failure categories with counts, and your recommendation:

## Task 5: RAG with citations
- Summary line from `compare_baseline.py`: 10 questions. RAG answers with at least one citation: 1/10. Answers citing a source that doesn't exist: 0/10. Answers saying 'not in my notes': 9/10.
- RAG clearly better (question + why):
  Q3 (string hashing overflow): RAG gave the double-hashing fix and cited the right source [S3] (string-hashing.md). Plain LLM gave the fix too but added wrong claims (10^9+7 called a Mersenne prime; blamed division).
- Plain LLM better or equal (question + why):
  Q1, Q2, Q4, Q5, Q8, Q9, Q10: plain LLM gave the correct idea (bipartite, Fibonacci + pigeonhole, Fenwick descent, binary search on f(x) vs f(x+1) + why the split loops, treap expected O(log n), backwards loop, gcd(k, p-1) roots). RAG said "not in my notes" because BM25 did not retrieve the right chunk.
  Q6, Q7: both weak. RAG said not found; plain LLM was confused (Q6 max 4 is right but the reasoning about light squares is wrong and the count is missing; Q7 first called 64 correct, then reversed, and only suggested brackets instead of fixing associativity).
- RAG failed (question + why):
  9/10 said "not in my notes". In 7 of them the gold article was not in the 5 sources (BM25 retrieval failed). In Q6 (bishops-on-chessboard.md at S2) and Q9 (knapsack.md at S5) the right article was retrieved but the chunk was not the part with the answer, so the model refused.
- *(Level 3)* refusal rate on unanswerable questions, citation faithfulness (x/10), prompt experiments:

## Reflection
- The most surprising thing this week: In the starting tasks it took me a lot of  time in thinking and coding. Sometimes even spanning 5 hours for 1 task(might also be because of techfest exhaustion but still the time and effort were real). What happened in the later tasks was that I completed it way before the expected timings. It took me around 2-3 hours for both Task 4 and Task 5. This was unexpected. The lesson I learnt was to keep on trying harder and things get easy in the end. I was a beginner in CP, but after reading some files in the corpus, it really feels I am upgrading my knowledge.
- What still feels fuzzy: I still need to use AI for debugging. Sometimes the errors aren't so obvious and even if they are, I am not able to spot the exact way to fix it.  Even for framing some queries I had to use AI because I was not able to frame good questions, I knew only a few neetcode problems.
- 3 questions for my mentor:
  1. Can I attempt Level 3 later and submit the previous one in the upcoming week?
  2. For debugging and experimenting, can you please also teach some useful powershell prompts like searching for a word or a function in a file, running some python code, editing the code in git through cmd etc.
  3. Are we expected to know the whole theory of DSA given in the textbook and articles? If that's the case Ill read through them. It got difficult while writing the queries I need to ask, so I had to take some help from AI. I am just a beginner right now, exploring CP. I have solved just a few neetcode problems.
