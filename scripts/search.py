"""Try your retrievers by hand.

Usage:
    python scripts/search.py "how to find shortest path with weights" --retriever bm25
    python scripts/search.py "..." --retriever dense -k 5
    python scripts/search.py "..." --retriever hybrid        (Task 3, Level 3)
"""
import _path  # noqa: F401
import argparse

from tutor.corpus import load_corpus
from tutor.retrievers import make_retriever


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("--retriever", default="bm25", choices=["bm25", "dense", "hybrid"])
    ap.add_argument("-k", type=int, default=5)
    args = ap.parse_args()

    retriever = make_retriever(args.retriever, load_corpus())
    for rank, (chunk, score) in enumerate(retriever.search(args.query, k=args.k), start=1):
        print(f"\n#{rank}  score={score:.3f}  {chunk.id}")
        print(f"    {chunk.title} > {chunk.section}")
        print("    " + chunk.text[:250].replace("\n", " ") + " ...")


if __name__ == "__main__":
    main()
