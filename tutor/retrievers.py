"""One place to build any retriever by name. Given; nothing to do here."""
from __future__ import annotations

from tutor import config


def make_retriever(name: str, chunks):
    from tutor.retrieval.bm25 import BM25Retriever

    if name == "bm25":
        return BM25Retriever(chunks)
    from tutor.retrieval.dense import DenseRetriever, HybridRetriever, SentenceTransformerEncoder

    encoder = SentenceTransformerEncoder(config.EMBED_MODEL)
    prefix = config.EMBED_QUERY_PREFIX
    dense = DenseRetriever(chunks, encoder, cache_dir=config.EMB_CACHE_DIR, query_prefix=prefix)
    if name == "dense":
        return dense
    if name == "hybrid":
        return HybridRetriever(BM25Retriever(chunks), dense)
    raise ValueError(f"unknown retriever: {name}")
