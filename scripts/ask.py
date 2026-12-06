"""Ask the tutor a question.

Usage:
    python scripts/ask.py "why does dijkstra fail with negative edges?"            # RAG, bm25
    python scripts/ask.py "..." --retriever dense
    python scripts/ask.py "..." --no-rag          # plain LLM, no sources (the baseline)
"""
import _path  # noqa: F401
import argparse

from tutor.rag import answer_with_rag, answer_without_rag


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("--retriever", default="bm25", choices=["bm25", "dense", "hybrid"])
    ap.add_argument("-k", type=int, default=5)
    ap.add_argument("--no-rag", action="store_true")
    args = ap.parse_args()

    if args.no_rag:
        print(answer_without_rag(args.question)["answer"])
        return

    from tutor.corpus import load_corpus
    from tutor.retrievers import make_retriever

    out = answer_with_rag(args.question, make_retriever(args.retriever, load_corpus()), k=args.k)
    print(out["answer"])
    print("\nSources:")
    for s in out["sources"]:
        mark = "*" if s["n"] in out["check"]["cited"] else " "
        print(f" {mark}[S{s['n']}] {s['doc']} | {s['section']}")
    if out["check"]["invalid"]:
        print(f"\nWARNING: the answer cites sources that don't exist: {out['check']['invalid']}")
    if not out["check"]["has_citation"] and not out["check"]["said_not_found"]:
        print("\nWARNING: the answer has no citations.")


if __name__ == "__main__":
    main()
