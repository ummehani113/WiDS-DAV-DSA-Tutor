"""Task 4: retrieval metrics."""
from tutor.eval.retrieval_metrics import hit_at_k, recall_at_k, reciprocal_rank

RET = ["a.md", "a.md", "c.md", "b.md", "d.md"]


def test_level1_hit_at_k():
    assert hit_at_k(RET, ["c.md"], 3)
    assert not hit_at_k(RET, ["c.md"], 2)
    assert not hit_at_k(RET, ["z.md"], 5)


def test_level2_recall_at_k():
    assert recall_at_k(RET, ["a.md", "b.md"], 1) == 0.5
    assert recall_at_k(RET, ["a.md", "b.md"], 4) == 1.0
    assert recall_at_k(RET, ["z.md"], 5) == 0.0
    assert recall_at_k(RET, [], 5) == 0.0


def test_level3_reciprocal_rank():
    assert reciprocal_rank(RET, ["a.md"]) == 1.0
    assert reciprocal_rank(RET, ["b.md"]) == 0.25
    assert reciprocal_rank(RET, ["b.md", "c.md"]) == 1 / 3
    assert reciprocal_rank(RET, ["z.md"]) == 0.0
