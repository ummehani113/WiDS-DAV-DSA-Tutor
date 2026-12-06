"""Task 1: chunking. Run only one level with:  pytest tests/week1 -k level1"""
from tutor.retrieval.chunker import (chunk_article, chunk_fixed_size, merge_small_sections,
                                     split_into_sections, split_large_section)

ARTICLE = """# Dijkstra Algorithm

Intro text about shortest paths.

## Algorithm

Main idea here.

### Restoring Shortest Paths

Keep a parent array.

```cpp
#include <vector>
## this is not a heading, it is inside code
int main() {}
```

## Proof

Proof text.

## Practice Problems

- [Problem 1](http://example.com)

### Hard ones

- [Problem 2](http://example.com)
"""


# ---------------- Level 1 ----------------
def test_level1_fixed_size_example():
    assert chunk_fixed_size("abcdefghij", size=4, overlap=1) == ["abcd", "defg", "ghij"]


def test_level1_fixed_size_covers_everything():
    text = "x" * 2500
    pieces = chunk_fixed_size(text, size=1000, overlap=100)
    assert all(len(p) <= 1000 for p in pieces)
    assert pieces[0] == text[:1000]
    assert pieces[1] == text[900:1900]
    assert pieces[-1].endswith("x") and sum(len(p) for p in pieces) >= len(text)


def test_level1_fixed_size_short_text():
    assert chunk_fixed_size("hello", size=10, overlap=2) == ["hello"]


# ---------------- Level 2 ----------------
def test_level2_sections_and_paths():
    paths = [p for p, _ in split_into_sections(ARTICLE)]
    assert paths == ["Introduction", "Algorithm", "Algorithm > Restoring Shortest Paths", "Proof"]


def test_level2_code_block_kept_and_not_split():
    sections = dict(split_into_sections(ARTICLE))
    body = sections["Algorithm > Restoring Shortest Paths"]
    assert "#include <vector>" in body
    assert "## this is not a heading" in body


def test_level2_title_and_noise_dropped():
    text = "\n".join(b for _, b in split_into_sections(ARTICLE))
    assert "# Dijkstra Algorithm" not in text
    assert "Problem 1" not in text and "Problem 2" not in text


def test_level2_bodies_are_stripped():
    for _, body in split_into_sections(ARTICLE):
        assert body == body.strip() and body


def test_level2_no_intro_when_empty():
    paths = [p for p, _ in split_into_sections("# T\n\n## A\n\ntext a\n")]
    assert paths == ["A"]


# ---------------- Level 3 ----------------
def test_level3_merge_small():
    sections = [("A", "x" * 500), ("B", "tiny"), ("C", "y" * 500)]
    assert merge_small_sections(sections, min_chars=300) == [
        ("A + B", "x" * 500 + "\n\ntiny"), ("C", "y" * 500)]


def test_level3_merge_small_first_section():
    sections = [("Introduction", "short intro"), ("A", "x" * 500)]
    assert merge_small_sections(sections, min_chars=300) == [
        ("Introduction + A", "short intro\n\n" + "x" * 500)]


def test_level3_split_large_on_paragraphs():
    paras = ["p" * 400 for _ in range(10)]
    parts = split_large_section("\n\n".join(paras), max_chars=1000)
    assert len(parts) > 1
    assert all(len(p) <= 1000 for p in parts)
    assert "\n\n".join(parts) == "\n\n".join(paras)


def test_level3_split_never_breaks_code():
    code = "```cpp\n" + "\n\n".join(f"int a{i} = {i};" for i in range(200)) + "\n```"
    body = "intro\n\n" + code + "\n\nafter"
    parts = split_large_section(body, max_chars=300)
    assert any(p.startswith("```cpp") and p.endswith("```") for p in parts)


# ---------------- whole pipeline ----------------
def test_level2_chunk_article_ids_unique_and_metadata():
    chunks = chunk_article(ARTICLE, "graph/dijkstra.md", use_size_rules=False)
    assert [c.id for c in chunks] == [f"graph/dijkstra.md#{i}" for i in range(len(chunks))]
    assert all(c.title == "Dijkstra Algorithm" for c in chunks)
    assert all(c.metadata["topic"] == "graph" for c in chunks)
