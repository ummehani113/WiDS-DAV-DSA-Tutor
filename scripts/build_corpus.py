"""Chunk every article and save the result to data/corpus.jsonl.

Usage:
    python scripts/build_corpus.py               # your heading-based chunker (Task 1, Level 2/3)
    python scripts/build_corpus.py --fixed       # the Level 1 fixed-size chunker, for comparison
    python scripts/build_corpus.py --no-size-rules   # headings only, no merge/split
"""
import _path  # noqa: F401
import argparse
import statistics

from tutor import config
from tutor.corpus import save_corpus
from tutor.retrieval.chunker import chunk_article, chunk_article_fixed

SRC = config.RAW_DIR / "cp-algorithms" / "src"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixed", action="store_true", help="use fixed-size chunks (Level 1)")
    ap.add_argument("--size", type=int, default=1000, help="fixed chunk size in characters")
    ap.add_argument("--no-size-rules", action="store_true", help="skip merge/split (Level 3)")
    ap.add_argument("--out", default=str(config.CORPUS_PATH))
    args = ap.parse_args()

    if not SRC.exists():
        raise SystemExit("Corpus not downloaded. Run: python scripts/fetch_corpus.py")

    chunks = []
    files = sorted(p for p in SRC.rglob("*.md") if p.parent != SRC)
    for path in files:
        doc = path.relative_to(SRC).as_posix()          # e.g. "graph/dijkstra.md"
        text = path.read_text(encoding="utf-8")
        if args.fixed:
            chunks += chunk_article_fixed(text, doc, size=args.size)
        else:
            chunks += chunk_article(text, doc, use_size_rules=not args.no_size_rules)

    ids = [c.id for c in chunks]
    assert len(ids) == len(set(ids)), "chunk ids must be unique"
    from pathlib import Path
    save_corpus(chunks, Path(args.out))

    sizes = sorted(len(c.text) for c in chunks)
    print(f"Articles: {len(files)}   Chunks: {len(chunks)}   -> {args.out}")
    print(f"Chunk size (characters): min {sizes[0]}, median {int(statistics.median(sizes))}, "
          f"max {sizes[-1]}")
    for lo, hi in [(0, 300), (300, 1000), (1000, 2500), (2500, 10**9)]:
        n = sum(lo <= s < hi for s in sizes)
        label = f"{lo}-{hi}" if hi < 10**9 else f"{lo}+"
        print(f"  {label:>10}: {'#' * max(1, n * 50 // len(sizes)) if n else ''} {n}")
    print("\nExample chunk:\n" + "-" * 60)
    example = next((c for c in chunks if c.doc == "graph/dijkstra.md"), chunks[0])
    print(example.index_text()[:600])


if __name__ == "__main__":
    main()
