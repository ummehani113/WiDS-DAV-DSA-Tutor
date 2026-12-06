# Retrieval 101

How a bot finds the right page. Five short parts, one per day; each part goes with one task.

| Part | Topic | Goes with |
|---|---|---|
| 1 | Why search at all? | Task 1 |
| 2 | Chunking: cutting the book into index cards | Task 1 |
| 3 | Keyword search and BM25, worked out by hand | Task 2 |
| 4 | Embeddings: searching by meaning | Task 3 |
| 5 | Measuring search: Recall@k and MRR | Task 4 |

---

## Part 1: Why search at all?

Our corpus (CP-Algorithms) is about **1.6 million characters**, roughly 400,000 tokens. We can't paste all of that into every question: it would be slow, expensive, and the model gets worse at finding the important bit in a huge pile of text.

So for each question we:
1. **search** the notes for the few most relevant pieces (the *retrieval* step), and
2. give **only those pieces** to the LLM (the *generation* step).

If step 1 finds the wrong pieces, step 2 can't save us. **Most RAG failures are search failures**, which is why most of this week is about search.

---

## Part 2: Chunking

We cut every article into **chunks**, smaller pieces that can be searched and handed to the LLM.

### The naive way: fixed size
Cut every 1,000 characters, no matter what.

```
...the algorithm keeps an array d[] of distances. Initially d[s] = 0 and all ot│her
vertices have d[v] = ∞. At each step we pick the unmarked vertex with the small│est ...
                                                                    cut here! ──┘
```

Problems:
- Cuts happen in the middle of sentences, formulas, even **in the middle of code**.
- One chunk can contain the end of one topic and the start of another, so it's about two things and good for neither.

**Overlap** (each chunk repeats the last ~100 characters of the previous one) helps a little, so a sentence cut at the edge still appears whole in one chunk.

### The better way: cut by concept
Articles are already organized by their authors into sections with headings:

```markdown
# Dijkstra Algorithm            ← the article title
...intro...
## Algorithm                    ← a section = one idea
### Restoring Shortest Paths    ← a sub-section
## Proof
## Implementation
## Practice Problems            ← just a list of links: useless for answering, drop it
```

Cutting at `##` / `###` headings gives chunks that are each about **one idea**. Three traps you'll handle in Task 1:

1. **`#` inside code is not a heading.** C++ has `#include <vector>`. We must track whether we're inside a code block (between ```` ``` ```` lines).
2. **Some sections are tiny** (a one-line intro), so we glue them onto a neighbour.
3. **Some sections are huge** (a long implementation), so we split them between paragraphs, never inside code.

### Metadata: labels on each card
Each chunk remembers where it came from:

```json
{"id": "graph/dijkstra.md#4", "doc": "graph/dijkstra.md", "title": "Dijkstra Algorithm",
 "section": "Implementation", "text": "...", "metadata": {"topic": "graph"}}
```

This lets us **cite** sources and **measure** whether search found the right article.

> 💡 **Small trick, big effect:** when searching we use `title + section + text`, not just the text. A chunk titled "Implementation" says nothing about Dijkstra in its body, but "Dijkstra Algorithm > Implementation" does.

---

## Part 3: Keyword search and BM25

### Step 0: tokenize
Turn text into a list of lowercase words, dropping **stopwords** (super common words like "the", "is", "how"):

```
"How does the Fenwick tree work?"  →  ["fenwick", "tree", "work"]
```

### Step 1: the simplest score
Count how many question words appear in the chunk. It works a bit, but it has three problems that BM25 fixes with three common-sense rules.

### The three rules

**Rule 1: rare words matter more.**
"tree" appears in many articles; "fenwick" appears in very few. Matching "fenwick" tells you much more. We measure rarity with **IDF**:

```
idf(word) = ln(1 + (N − df + 0.5) / (df + 0.5))

N  = number of chunks
df = number of chunks that contain the word
```
A word in few chunks gets a big IDF; a word in most chunks gets one close to 0.

**Rule 2: repeating a word helps, but less and less.**
A chunk that says "negative" 3 times is probably more about negative weights than one that says it once, but a chunk that says it 30 times isn't 30× better. This is **saturation**, controlled by **k1** (usually 1.2–2.0).

**Rule 3: long chunks shouldn't win just by being long.**
A long chunk contains more words, so it matches more by accident. We compare each chunk's length to the **average** length and scale down long ones. How strongly is controlled by **b** (0 = ignore length, 1 = full correction; usually 0.75).

### The formula
For each query word `t`, add up:

```
idf(t) × tf × (k1 + 1) / (tf + k1 × (1 − b + b × len / avgdl))
         └────────── rule 2 ──────────┘      └──── rule 3 ────┘
tf    = how many times t appears in this chunk
len   = this chunk's length in words;   avgdl = average chunk length
```

### Worked example (do this once by hand, then your code does it 1,000 times)

Three tiny "chunks" (already tokenized):

| | words | length |
|---|---|---|
| D1 | dijkstra shortest path non negative weights | 6 |
| D2 | bellman ford shortest path negative weights negative cycles | 8 |
| D3 | segment tree range sum query | 5 |

N = 3, average length = (6 + 8 + 5) / 3 = 6.33. We use k1 = 1.5, b = 0.75.

Query: **"negative weights"**

**IDF.** "negative" is in 2 of 3 chunks: `ln(1 + (3 − 2 + 0.5)/(2 + 0.5)) = ln(1.6) = 0.470`. "weights" is also in 2 chunks, so it is also **0.470**. (Compare: "dijkstra", in only 1 chunk, would get `ln(1 + 2.5/1.5) = 0.981`, which is rule 1 in action.)

**Length part for each chunk:** `k1 × (1 − b + b × len/avgdl)`
- D1: 1.5 × (0.25 + 0.75 × 6/6.33) = **1.441**
- D2: 1.5 × (0.25 + 0.75 × 8/6.33) = **1.796** (longer, so a bigger number, so a smaller score)

**Word part** `tf × 2.5 / (tf + length part)`:

| | "negative" | "weights" |
|---|---|---|
| D1 | 1 × 2.5 / (1 + 1.441) = **1.024** | 1.024 |
| D2 | 2 × 2.5 / (2 + 1.796) = **1.317** | 1 × 2.5 / (1 + 1.796) = **0.894** |

**Final scores:**
- D1 = 0.470 × 1.024 + 0.470 × 1.024 = **0.963**
- D2 = 0.470 × 1.317 + 0.470 × 0.894 = **1.039**
- D3 = **0** (no matching words)

D2 wins, but only just. It says "negative" twice (rule 2 helps it), but it is longer (rule 3 holds it back). Notice that saying "negative" twice gave 1.317, not 2 × 1.024 = 2.048: that's saturation.

> ✅ Your Task 2 tests check your code against exactly this formula.

### What BM25 can't do
BM25 only matches **exact words**. "How do I order tasks so each comes after its dependencies?" never says "topological", so BM25 struggles. Different spellings ("colour" vs "color") and synonyms ("cheapest" vs "minimum") also miss. That's what Part 4 fixes.

---

## Part 4: Embeddings, searching by meaning

### Text as a list of numbers
An **embedding model** (a small neural network) turns any text into a list of a few hundred numbers, a **vector**. It is trained so that **texts with similar meaning get similar vectors**:

```
"shortest route when roads have costs"  → [ 0.12, −0.48,  0.33, ...]  ┐ close
"Dijkstra's algorithm"                  → [ 0.10, −0.51,  0.29, ...]  ┘
"segment tree range minimum"            → [−0.61,  0.07, −0.22, ...]    far away
```

We use `all-MiniLM-L6-v2`: small (~90 MB), fast on a laptop CPU, and decent quality. Each text becomes 384 numbers.

### How close are two vectors? Cosine similarity
Picture vectors as arrows. Two arrows pointing the **same direction** mean similar meaning, whatever their length:

```
cos_sim(a, b) = (a · b) / (|a| × |b|)

 1.0 → same direction (very similar)
 0.0 → at right angles (unrelated)
−1.0 → opposite directions
```

Tiny example with 2 numbers:
- a = [1, 0], b = [3, 0]: same direction, cos = **1.0**
- a = [1, 0], b = [1, 1]: 45° apart, cos = 1 / (1 × 1.414) = **0.707**
- a = [1, 0], b = [0, 2]: right angle, cos = **0.0**

**Speed trick:** if we **normalize** every vector to length 1 once, then cosine similarity is just the dot product `a · b`. And comparing the question with *all* 1,100 chunks at once is a single matrix multiplication: `matrix @ question_vector`.

### Embeddings vs BM25

| | BM25 (keywords) | Embeddings (meaning) |
|---|---|---|
| Finds synonyms / rephrasings | ❌ | ✅ |
| Exact names ("Fenwick", "Z-function") | ✅ very good | ⚠️ sometimes worse |
| Needs a model | No | Yes (download + compute) |
| Easy to explain why it matched | ✅ | ❌ (it's just numbers) |

Neither always wins, which is why the best systems use **both** (hybrid search, Task 3 Level 3 and Week 3).

---

## Part 5: Measuring search

"It seems to work" isn't good enough. We need numbers.

### The setup
1. Write test questions **in your own words** (like a real student would ask).
2. For each one, note the **gold doc(s)**: the article(s) that truly contain the answer.
3. Run the search and check where the gold docs show up.

### Hit@k and Recall@k
**Hit@k:** is a correct article anywhere in the top k results? Yes or no.

**Recall@k:** what fraction of the correct articles are in the top k? (Same as Hit@k when there's only one correct article.) We average it over all questions.

Example: the question is "Why does Dijkstra fail with negative edges?" and the gold docs are `bellman_ford.md` and `dijkstra.md`.

| Rank | Search returned | Gold? |
|---|---|---|
| 1 | bellman_ford.md | ✅ |
| 2 | min_cost_flow.md | |
| 3 | floyd_warshall.md | |
| 4 | dijkstra.md | ✅ |

- Recall@1 = 1/2 = **0.5** (found 1 of the 2 gold docs in the top 1)
- Recall@3 = 1/2 = **0.5**
- Recall@5 = 2/2 = **1.0**

### MRR: how high was the first right answer?
**Reciprocal rank** = 1 / (position of the first correct result). 1st place → 1, 2nd → 0.5, 4th → 0.25, never → 0. The average over all questions is the **MRR** (Mean Reciprocal Rank). In the example above, RR = 1/1 = **1.0**.

Why have both? Recall@5 tells you whether the right page *got into* the top 5 we hand to the LLM. MRR tells you whether it was near the **top**, and models pay the most attention to the first sources.

### Two rules that keep the numbers honest
1. **Don't copy the corpus.** If a test question is a sentence copied from the article, search is unrealistically easy. That's called **leakage**, and our validator checks for it.
2. **Look at the failures, not just the average.** "Recall@5 = 0.7" is a number. "BM25 failed on 3 questions because students wrote 'colour' and the notes say 'color'" is an insight. This is called **error analysis**.

---

**Check yourself:**
1. Why is cutting at headings better than cutting every 1,000 characters?
2. In the worked example, why didn't D2 get double the score for saying "negative" twice?
3. Give a question where embeddings should beat BM25, and one where BM25 should win.
4. If Recall@5 is high but MRR is low, what does that tell you?
