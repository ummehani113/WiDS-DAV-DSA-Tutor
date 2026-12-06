"""Check benchmark question files before you open a pull request.

Usage:
    python benchmark/validate.py                         # check every file
    python benchmark/validate.py concept_set/yourname.jsonl

Checks:
  1. every line is valid JSON with the required fields and types
  2. ids are unique across ALL files
  3. every gold doc is a real article in the corpus
  4. leak check: the question / reference answer must be in YOUR words, not copied from
     the corpus (we flag any 8 words in a row that also appear in the corpus)
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "raw" / "cp-algorithms" / "src"
REQUIRED = {"id": str, "author": str, "question": str, "topic": str, "difficulty": str,
            "gold_docs": list, "reference_answer": str}
DIFFICULTIES = {"easy", "medium", "hard"}
NGRAM = 8


def words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def ngrams(ws, n=NGRAM):
    return {" ".join(ws[i:i + n]) for i in range(len(ws) - n + 1)}


def main():
    folder = ROOT / "benchmark" / "concept_set"
    targets = [ROOT / "benchmark" / a for a in sys.argv[1:]] or sorted(folder.glob("*.jsonl"))
    all_files = sorted(folder.glob("*.jsonl"))

    if not SRC.exists():
        sys.exit("Corpus not found. Run: python scripts/fetch_corpus.py")
    articles = {p.relative_to(SRC).as_posix() for p in SRC.rglob("*.md") if p.parent != SRC}
    corpus_ngrams = set()
    for p in SRC.rglob("*.md"):
        corpus_ngrams |= ngrams(words(p.read_text(encoding="utf-8")))

    seen_ids = {}
    for f in all_files:
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            try:
                qid = json.loads(line).get("id") if line.strip() else None
            except json.JSONDecodeError:
                continue
            if qid:
                seen_ids.setdefault(qid, []).append(f"{f.name}:{n}")

    errors, warnings, count = [], [], 0
    for f in targets:
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            where = f"{f.name}:{n}"
            try:
                q = json.loads(line)
            except json.JSONDecodeError as e:
                errors.append(f"{where}: not valid JSON ({e})")
                continue
            count += 1
            for key, typ in REQUIRED.items():
                if key not in q:
                    errors.append(f"{where}: missing field '{key}'")
                elif not isinstance(q[key], typ):
                    errors.append(f"{where}: '{key}' should be a {typ.__name__}")
            if errors and errors[-1].startswith(where):
                continue
            if len(seen_ids.get(q["id"], [])) > 1:
                errors.append(f"{where}: id '{q['id']}' is used more than once: {seen_ids[q['id']]}")
            if q["difficulty"] not in DIFFICULTIES:
                errors.append(f"{where}: difficulty must be one of {sorted(DIFFICULTIES)}")
            if not q["gold_docs"]:
                errors.append(f"{where}: gold_docs is empty")
            for d in q["gold_docs"]:
                if d not in articles:
                    errors.append(f"{where}: gold doc '{d}' is not an article in the corpus "
                                  "(use the path under src/, e.g. 'graph/dijkstra.md')")
            if len(words(q["question"])) < 5:
                warnings.append(f"{where}: question is very short; write it like a real student doubt")
            for field in ("question", "reference_answer"):
                copied = ngrams(words(q[field])) & corpus_ngrams
                if copied:
                    errors.append(f"{where}: {field} copies text from the corpus "
                                  f"(e.g. \"{sorted(copied)[0]}\"). Rewrite it in your own words.")

    for w in warnings:
        print("WARNING:", w)
    for e in errors:
        print("ERROR:  ", e)
    print(f"\nChecked {count} questions in {len(targets)} file(s): "
          f"{len(errors)} errors, {len(warnings)} warnings.")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
