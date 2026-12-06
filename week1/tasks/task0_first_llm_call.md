# Task 0: Your First LLM Call

**Time:** ~2 hours · **File:** `tutor/llm.py` · **Tests:** `pytest tests/week1 -k task0`

## What you're building, in plain words

A small function, `chat()`, that sends messages to an LLM from Python and returns its reply. Every LLM call in the whole project goes through this one function, so later we can add logging, retries or a different provider in one place.

Then you'll use it to **catch an LLM being wrong**, which is the reason this whole project exists.

**Read first:** [LLM basics](../resources/llm_basics.md) (20 min).

---

## Level 1: Make the call work

**Before you start:** `python setup/verify_setup.py` shows ✅ for `.env settings`. (If not, go back to the [setup guide](../../setup/setup_guide.md), Step 5.)

1. Open `tutor/llm.py` and find `chat()`. Read the TODO.
2. Fill it in. You need about 4 lines:
   - get the client with `get_client()`
   - call `client.chat.completions.create(...)` with `model`, `messages`, `temperature` and `max_tokens`
   - return `response.choices[0].message.content` (or `""` if it is `None`)
3. Check it:

```bash
pytest tests/week1 -k task0              # uses a fake LLM, no internet needed
python setup/verify_setup.py --llm       # a real call: should print "pong"
python scripts/ask.py "What is a heap?" --no-rag
```

`--no-rag` means "just ask the LLM, no searching". That's our **baseline**.

> 🆘 **Stuck?** `404 / model not found` means your `LLM_MODEL` name is outdated, so copy a current one from your provider's model list. `401` means your key is wrong. `429` means rate limit: wait a minute.

## Level 2: Hunt for hallucinations

Ask the plain LLM **at least 6 DSA questions** with `--no-rag`. Mix:
- 2 easy ones ("What's the time complexity of binary search?")
- 2 tricky ones, e.g.
  - "Can Dijkstra's algorithm handle negative edge weights if there are no negative cycles?"
  - "What is the time complexity of building a heap from n elements?" (Many people say O(n log n). Is that right?)
  - "Does DSU with only path compression (no union by rank) run in O(α(n)) per operation?"
- 2 about something niche (an algorithm from CP-Algorithms you've never heard of, like "Lyndon factorization" or "sqrt tree")

For each answer, check it against CP-Algorithms or a textbook. **Write down every answer that is wrong, vague, or confidently over-simplified**, with what the correct answer is. You need at least **one** for your report. If your model gets everything right, try a smaller/faster model or a more niche question.

Then try **changing the system prompt**. In Python:

```python
from tutor import llm
print(llm.ask("Explain two pointers", system="You are a tutor for a first-year student. Use one small example. Max 5 sentences."))
print(llm.ask("Explain two pointers", system="You are a pirate."))
```

Note how much the system message changes the answer. In Task 5 the system prompt is what forces the model to use our sources.

## Level 3: Make it robust and measurable

Free APIs fail sometimes, and in Week 4 we'll report **cost and speed per question**, so let's prepare.

1. **Retries.** Make `chat()` retry when the API raises an error (rate limit, timeout): try up to `retries` times, waiting longer each time (5s, 10s, 20s...). This is called **exponential backoff**. Re-raise the error after the last attempt.
2. **Logging.** Make every call record a small dict in a module-level list `LOG`: the model, the time taken (`time.perf_counter()` before and after), and the token counts from `response.usage` (`prompt_tokens`, `completion_tokens`). Write a tiny helper `summary()` that prints the number of calls, average latency and total tokens.
3. **Temperature experiment.** Ask the same question 3 times at temperature 0 and 3 times at 1.0. How different are the answers? Why do we use 0 for experiments?

(The tests don't check Level 3; your report does.)

---

## For your report (`reports/week1.md`, section "Task 0")
- Which provider and model you used.
- The best hallucination you caught: question, LLM answer, correct answer, and **why** you think the model got it wrong.
- One sentence on what the system prompt changed.
- *(Level 3)* average latency and tokens per call; what temperature changed.

## ⭐ Want more?
Try the same tricky questions on two different models (e.g. a small and a large one on Groq). Does the bigger model hallucinate less? Note it, because it's a preview of the "small vs large model" experiment in Week 4.

---
← [Week 1](../README.md) · Next → [Task 1: corpus and chunking](task1_corpus_and_chunking.md)
