"""Task 4: measure your retrievers on the benchmark questions.

Usage:
    python scripts/eval_retrieval.py                       # bm25 and dense
    python scripts/eval_retrieval.py --retrievers bm25     # only bm25 (no model download)
    python scripts/eval_retrieval.py --only <your_file>.jsonl
    python scripts/eval_retrieval.py --corpus data/corpus_fixed.jsonl   (chunking experiment)
Writes a full per-question report to outputs/retrieval_eval.json
"""
import _path  # noqa: F401
import argparse
import json
from pathlib import Path

from tutor import config
from tutor.corpus import load_corpus, load_questions
from tutor.eval.retrieval_metrics import evaluate_retriever
from tutor.retrievers import make_retriever


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retrievers", nargs="+", default=["bm25", "dense"],
                    choices=["bm25", "dense", "hybrid"])
    ap.add_argument("--only", help="evaluate only this file from benchmark/concept_set/")
    ap.add_argument("--corpus", default=str(config.CORPUS_PATH))
    ap.add_argument("--show-misses", type=int, default=5)
    args = ap.parse_args()

    chunks = load_corpus(Path(args.corpus))
    questions = load_questions()
    if args.only:
        questions = [q for q in questions if q["_file"].startswith(args.only)]
    if not questions:
        raise SystemExit("No questions found in benchmark/concept_set/")
    print(f"{len(questions)} questions, {len(chunks)} chunks\n")

    results = {}
    for name in args.retrievers:
        results[name] = evaluate_retriever(make_retriever(name, chunks), questions)

    metrics = list(next(iter(results.values()))["summary"].keys())
    print("| retriever | " + " | ".join(metrics) + " |")
    print("|---|" + "---|" * len(metrics))
    for name, res in results.items():
        print(f"| {name} | " + " | ".join(f"{res['summary'][m]:.2f}" for m in metrics) + " |")

    for name, res in results.items():
        misses = [r for r in res["rows"] if r["recall@5"] < 1.0]
        print(f"\n{name}: {len(misses)} questions where the right article was NOT in the top 5")
        for r in misses[: args.show_misses]:
            print(f"  - {r['id']}: {r['question']}")
            print(f"      wanted {r['gold_docs']}  got {r['retrieved'][:3]}")

    config.OUTPUT_DIR.mkdir(exist_ok=True)
    out = config.OUTPUT_DIR / "retrieval_eval.json"
    out.write_text(json.dumps(results, indent=2))
    print(f"\nFull report: {out}")


if __name__ == "__main__":
    main()
