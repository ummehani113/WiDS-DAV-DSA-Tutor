"""Task 5: plain LLM vs RAG, side by side, on your benchmark questions.

Usage:
    python scripts/compare_baseline.py --only <your_file>.jsonl [--retriever bm25]
Writes outputs/baseline_vs_rag.md, which you read and judge in your report.
"""
import _path  # noqa: F401
import argparse
import time

from tutor import config
from tutor.corpus import load_corpus, load_questions
from tutor.rag import answer_with_rag, answer_without_rag
from tutor.retrievers import make_retriever


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", required=True, help="your file in benchmark/concept_set/")
    ap.add_argument("--retriever", default="bm25", choices=["bm25", "dense", "hybrid"])
    ap.add_argument("--extra", nargs="*", default=[],
                    help="extra questions, e.g. ones the notes can't answer (Level 3)")
    args = ap.parse_args()

    questions = [q for q in load_questions() if q["_file"].startswith(args.only)]
    questions += [{"id": f"extra-{i}", "question": t, "reference_answer": "(none)"}
                  for i, t in enumerate(args.extra, 1)]
    retriever = make_retriever(args.retriever, load_corpus())

    lines = ["# Plain LLM vs RAG\n"]
    stats = {"cited": 0, "invalid": 0, "not_found": 0}
    for q in questions:
        plain = answer_without_rag(q["question"])
        rag = answer_with_rag(q["question"], retriever)
        c = rag["check"]
        stats["cited"] += c["has_citation"]
        stats["invalid"] += bool(c["invalid"])
        stats["not_found"] += c["said_not_found"]
        lines += [f"## {q['id']}: {q['question']}\n",
                  f"**Reference answer:** {q.get('reference_answer', '')}\n",
                  f"### Plain LLM\n{plain['answer']}\n",
                  f"### RAG ({args.retriever})\n{rag['answer']}\n",
                  "Sources: " + ", ".join(f"[S{s['n']}] {s['doc']}" for s in rag["sources"]) + "\n",
                  f"Citation check: cited={c['cited']} invalid={c['invalid']} "
                  f"not_found={c['said_not_found']}\n",
                  "**My verdict:** (which answer is better and why?)\n", "---\n"]
        time.sleep(1)  # be gentle with free-tier rate limits

    n = len(questions)
    summary = (f"\n**Summary:** {n} questions. RAG answers with at least one citation: "
               f"{stats['cited']}/{n}. Answers citing a source that doesn't exist: "
               f"{stats['invalid']}/{n}. Answers saying 'not in my notes': {stats['not_found']}/{n}.\n")
    lines.insert(1, summary)
    config.OUTPUT_DIR.mkdir(exist_ok=True)
    out = config.OUTPUT_DIR / "baseline_vs_rag.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(summary)
    print(f"Written to {out}. Open it and fill in 'My verdict' for each question.")


if __name__ == "__main__":
    main()
