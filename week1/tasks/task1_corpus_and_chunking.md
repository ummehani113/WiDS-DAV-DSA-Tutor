# Task 1: Build the Corpus (the Bot's Textbook)

**Time:** ~3 hours · **File:** `tutor/retrieval/chunker.py` · **Tests:** `pytest tests/week1 -k task1`

## What you're building, in plain words

You'll download ~164 articles from CP-Algorithms and cut them into **chunks**: small pieces, each about one idea, each labelled with where it came from. Search (Tasks 2–3) will look through these chunks, and the LLM (Task 5) will read them.

**Why it matters:** search can only find what chunking created. A chunk that mixes two topics, or a code block cut in half, means bad search results and bad answers, however clever everything else is.

**Read first:** [Retrieval 101](../resources/retrieval_101.md), Parts 1–2.

---

## Level 1: Look at the data, then chunk the naive way

1. Download the corpus:

```bash
python scripts/fetch_corpus.py
```

2. **Open the files and look at them.** This is the most underrated step in any ML project. Open `data/raw/cp-algorithms/src/graph/dijkstra.md` in your editor. Notice:
   - the `---` block at the top (front matter: metadata, not content)
   - `# Title`, then `##` / `###` headings
   - math written like `$O(n \log n)$`
   - code blocks between ```` ``` ```` lines, containing `#include`
   - a "Practice Problems" section at the end that is just links

   Open 2–3 more articles from different folders (`dynamic_programming/`, `string/`...).

3. Implement **`chunk_fixed_size(text, size, overlap)`**: cut text into pieces of `size` characters, each starting `size - overlap` after the previous one.

```bash
pytest tests/week1 -k "task1 and level1"
```

4. Build a fixed-size corpus and look at a few chunks:

```bash
python scripts/build_corpus.py --fixed --out data/corpus_fixed.jsonl
```

Open `data/corpus_fixed.jsonl` and find **2 chunks that were cut badly**: in the middle of code, in the middle of a sentence, or mixing two topics. Copy them into your notes.

## Level 2: Chunk by headings (the real chunker)

Implement **`split_into_sections(markdown)`**. The full rules are in its docstring; in short:

- a new section starts at each `## ` or `### ` line
- **lines inside code blocks are never headings** (watch out for `#include` and C++ comments)
- `###` sections get a path like `"Algorithm > Implementation"`
- text before the first `##` is the `"Introduction"`
- noise sections like "Practice Problems" (and their sub-sections) are dropped

> 💡 **How to think about it:** go line by line, keeping a few variables: *am I inside a code block?*, *what's the current `##` heading?*, *am I inside a noise section?* The TODO has a suggested plan.

```bash
pytest tests/week1 -k "task1 and level2"
python scripts/build_corpus.py --no-size-rules
```

The script prints how many chunks you made, their size distribution and an example. Compare with the fixed-size corpus: **how many chunks now, and what's the smallest and largest?**

## Level 3: Make chunk sizes sensible

With headings alone, some chunks are a single line ("Introduction: *This article is about X*") and some are 7,000+ characters of code. Both are bad: tiny chunks carry no context, and huge chunks bury the useful sentence.

1. **`merge_small_sections(sections, min_chars=300)`**: glue tiny sections onto their neighbour.
2. **`split_large_section(body, max_chars=2500)`**: split long sections between paragraphs, **never inside a code block** (the helper `_blocks()` already keeps code blocks whole).

```bash
pytest tests/week1 -k task1
python scripts/build_corpus.py          # this is now your main corpus
```

3. **Think about the numbers.** Why 300 and 2500? Try other values (they're parameters of `chunk_article`). In Task 4 Level 3 you'll **measure** which chunking gives the best search.

> 📊 For reference, the mentors' version gives about 1,100 chunks with a median size around 1,200 characters. Yours doesn't have to match exactly.

---

## For your report ("Task 1")
- Corpus stats: number of articles, number of chunks, min / median / max size, for **fixed-size** and **heading-based**.
- The 2 badly cut fixed-size chunks you found, and why they'd hurt search.
- One design decision you made (e.g. what counts as noise, or your min/max sizes) and why.

## ⭐ Want more?
- **Contextual chunks:** right now each chunk's search text is `title > section + text`. Read the [Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval) post: they ask an LLM to write a one-sentence summary of where each chunk fits in its article. Try it on 20 chunks by hand. Is it better? (We'll revisit this in Week 3.)
- **Difficulty metadata:** could you tag each chunk as beginner / intermediate / advanced? How would you check whether your tags are right?

---
← [Task 0](task0_first_llm_call.md) · Next → [Task 2: BM25 from scratch](task2_bm25.md)
