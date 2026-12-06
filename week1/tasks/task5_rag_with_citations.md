# Task 5: RAG with Citations (the Open-Book Answer)

**Time:** ~3 hours · **File:** `tutor/rag.py` · **Tests:** `pytest tests/week1 -k task5`

## What you're building, in plain words

Everything comes together:

1. **Retrieve:** search the notes for the 5 best chunks (your Tasks 2–3).
2. **Augment:** put those chunks into the prompt as numbered sources `[S1]`...`[S5]`.
3. **Generate:** the LLM answers using **only** those sources and cites them after each sentence. If the sources don't contain the answer, it must say *"I couldn't find this in my notes."*
4. **Check:** your code checks the answer's citations. Did it cite anything? Did it cite a source that doesn't exist (a made-up `[S9]` when there were only 5)?

Then you compare it fairly against the **plain LLM** from Task 0, on your own benchmark questions.

**Why it matters:** citations make answers **checkable**. A student can click through to the source; we can detect fake citations automatically. And "I don't know" is far better for a tutor than a confident wrong answer.

---

## Level 1: Find the citations

Implement **`extract_citations(answer)`**: return the cited source numbers, in order, without repeats.

```
"Use a heap [S2]. It runs in O(m log n) [S1][S2]."  →  [2, 1]
```

```bash
pytest tests/week1 -k "task5 and level1"
```

> 💡 This is a regular expression job. `re.finditer` + a pattern that matches `[`, optional spaces, `S` or `s`, digits, optional spaces, `]`. Test your pattern at [regex101.com](https://regex101.com) (choose the Python flavour).

## Level 2: The prompt and the checker

1. **`format_sources(chunks)`**: number the chunks as `[S1] (doc | title > section)` followed by the text.
2. **`build_messages(question, chunks)`**: the system prompt (`SYSTEM_PROMPT` is given; read it!) plus a user message containing the sources, then the question.
3. **`check_citations(answer, num_sources)`**: which numbers were cited, which are invalid, did it cite anything, did it say "not found".

```bash
pytest tests/week1 -k task5
```

4. **Try it:**

```bash
python scripts/ask.py "why does dijkstra fail with negative edges?"
python scripts/ask.py "why does dijkstra fail with negative edges?" --retriever dense
python scripts/ask.py "why does dijkstra fail with negative edges?" --no-rag
```

The RAG version prints the answer, then the sources, with `*` next to the ones actually cited. **Open one cited chunk and check that the sentence really says what the answer claims.**

5. **The fair comparison.** Run plain LLM vs RAG on your 10 benchmark questions:

```bash
python scripts/compare_baseline.py --only <your-github-username>.jsonl --retriever bm25
```

This writes `outputs/baseline_vs_rag.md`. **Open it and fill in "My verdict" for every question:** which answer is better, compared with your reference answer, and why? Be honest: sometimes the plain LLM wins (for example, when search found the wrong chunks).

## Level 3: Breaking it on purpose

A good engineer tries to break their own system.

1. **"Not in my notes" test.** Write 5 questions the corpus **can't** answer: DSA topics CP-Algorithms doesn't cover, or off-topic ones ("How do I center a div?", "Explain the Raft consensus algorithm"). Run them:

```bash
python scripts/compare_baseline.py --only <you>.jsonl --extra "How do I center a div in CSS?" "Explain the Raft consensus algorithm"
```

How often does the RAG bot correctly say it couldn't find it? How often does it answer anyway? That count is your **refusal rate**.

2. **Citation faithfulness.** A citation can be *valid* (the number exists) but *unfaithful* (the source doesn't support the sentence). Check 10 cited sentences by hand. How many are actually supported? This number is part of the **hallucination rate** we'll measure properly in Week 4.
3. **Prompt experiments.** Change one thing at a time in `SYSTEM_PROMPT` and re-run your questions:
   - remove the "If the sources do not contain the answer..." rule. Do refusals disappear?
   - change `k` (number of sources) from 5 to 2 and to 10. More sources means more chance the right one is there, but also more noise.
   
   Write down what changed. **Change one thing at a time**, otherwise you can't tell which change mattered.
4. **Retriever choice.** Run `compare_baseline.py` with `--retriever bm25`, `dense` and `hybrid`. Does better Recall@5 (Task 4) lead to better answers?

---

## For your report ("Task 5")
- The summary line from `compare_baseline.py` (citation rate, invalid citations, not-found count).
- 3 questions with your verdicts: one where RAG clearly won, one where the plain LLM won or tied, one where RAG failed, and **why**.
- *(Level 3)* refusal rate on unanswerable questions, citation faithfulness (x/10), what each prompt experiment changed.

## ⭐ Want more?
- **Answer in steps:** ask the model to first list which sources are relevant, then answer. Does it cite more accurately?
- **Show sources nicely:** print each cited chunk's first 2 lines under the answer, like footnotes. In Week 4 this goes into the app.

---
← [Task 4](task4_benchmark_and_eval.md) · Back to → [Week 1](../README.md) · Then write your [report](../report_template.md)
