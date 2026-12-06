"""Reading and writing the chunked corpus (data/corpus.jsonl). Given; nothing to do here."""
from __future__ import annotations

import json
from pathlib import Path

from tutor import config
from tutor.retrieval.chunker import Chunk


def save_corpus(chunks: list[Chunk], path: Path = config.CORPUS_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c.to_dict(), ensure_ascii=False) + "\n")


def load_corpus(path: Path = config.CORPUS_PATH) -> list[Chunk]:
    if not Path(path).exists():
        raise FileNotFoundError(
            f"{path} not found. Run `python scripts/fetch_corpus.py` and then "
            "`python scripts/build_corpus.py` first."
        )
    with open(path, encoding="utf-8") as f:
        return [Chunk(**json.loads(line)) for line in f if line.strip()]


def load_questions(folder: Path = config.BENCHMARK_DIR / "concept_set") -> list[dict]:
    """Load every *.jsonl file in benchmark/concept_set/ (one question per line)."""
    questions = []
    for file in sorted(Path(folder).glob("*.jsonl")):
        with open(file, encoding="utf-8") as f:
            for n, line in enumerate(f, start=1):
                if line.strip():
                    q = json.loads(line)
                    q["_file"] = f"{file.name}:{n}"
                    questions.append(q)
    return questions
