"""
Retriever — Handles query embedding and top-K retrieval from the vector store.
"""
import time
import logging
from dataclasses import dataclass
from app.config import TOP_K, MIN_RETRIEVAL_SCORE
from app.rag.embeddings import embed_query
from app.rag.vector_store import search, is_index_ready

logger = logging.getLogger("voxrag.retriever")


@dataclass
class RetrievalResult:
    chunks: list[dict]
    scores: list[float]
    query: str
    top_k: int
    latency_ms: float
    avg_score: float
    max_score: float
    above_threshold: int


def retrieve(query: str, top_k: int = None) -> RetrievalResult:
    """
    Embed a query and retrieve the top-K most relevant chunks.
    Returns structured RetrievalResult with timing and score info.
    """
    top_k = top_k or TOP_K

    if not is_index_ready():
        raise RuntimeError("Vector index not loaded. Run build_index.py first.")

    start = time.perf_counter()

    # Embed the query
    query_vec = embed_query(query)

    # Search FAISS
    results = search(query_vec, top_k=top_k)

    elapsed_ms = (time.perf_counter() - start) * 1000

    scores = [r["similarity_score"] for r in results]
    above_threshold = sum(1 for s in scores if s >= MIN_RETRIEVAL_SCORE)

    return RetrievalResult(
        chunks=results,
        scores=scores,
        query=query,
        top_k=top_k,
        latency_ms=round(elapsed_ms, 2),
        avg_score=round(sum(scores) / len(scores), 4) if scores else 0.0,
        max_score=round(max(scores), 4) if scores else 0.0,
        above_threshold=above_threshold,
    )
