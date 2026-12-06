"""Task 5: RAG prompt and citation checks. No LLM calls."""
from tutor.rag import NOT_FOUND, build_messages, check_citations, extract_citations, format_sources
from tutor.retrieval.chunker import Chunk

CHUNKS = [Chunk(id="graph/dijkstra.md#4", doc="graph/dijkstra.md", title="Dijkstra Algorithm",
                section="Implementation", text="Use a priority queue."),
          Chunk(id="graph/bellman_ford.md#0", doc="graph/bellman_ford.md", title="Bellman-Ford",
                section="Introduction", text="Works with negative weights.")]


def test_level1_extract_citations():
    assert extract_citations("Use a heap [S2]. It is O(m log n) [S1][S2].") == [2, 1]
    assert extract_citations("see [ s3 ] and [S10]") == [3, 10]
    assert extract_citations("no sources here, [1] is not a citation") == []


def test_level2_format_sources():
    text = format_sources(CHUNKS)
    assert text.startswith("[S1] (graph/dijkstra.md | Dijkstra Algorithm > Implementation)\n"
                           "Use a priority queue.")
    assert "\n\n[S2] (graph/bellman_ford.md | Bellman-Ford > Introduction)\n" in text


def test_level2_build_messages():
    msgs = build_messages("Why a heap?", CHUNKS)
    assert [m["role"] for m in msgs] == ["system", "user"]
    assert "[S1]" in msgs[1]["content"] and "[S2]" in msgs[1]["content"]
    assert msgs[1]["content"].rstrip().endswith("Why a heap?")
    assert NOT_FOUND in msgs[0]["content"]


def test_level2_check_citations():
    c = check_citations("Heap [S1]. Also [S7].", num_sources=5)
    assert c["cited"] == [1, 7] and c["invalid"] == [7] and c["has_citation"]
    c = check_citations(NOT_FOUND.upper(), num_sources=5)
    assert c["said_not_found"] and not c["has_citation"] and c["invalid"] == []
