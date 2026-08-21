"""
Relevance Guard — Checks if the query is relevant to retrieved content.
"""
import logging
from app.config import RELEVANCE_THRESHOLD

logger = logging.getLogger("voxrag.guardrails.relevance")


def check_relevance(query: str, chunks: list[dict], threshold: float = None) -> dict:
    """
    Check if retrieved chunks are relevant to the query.
    Uses similarity scores from retrieval as the relevance signal.
    """
    threshold = threshold or RELEVANCE_THRESHOLD

    if not chunks:
        return {"relevant": False, "reason": "No chunks retrieved", "max_score": 0.0, "avg_score": 0.0}

    scores = [c.get("similarity_score", 0.0) for c in chunks]
    max_score = max(scores)
    avg_score = sum(scores) / len(scores)
    above = sum(1 for s in scores if s >= threshold)

    relevant = max_score >= threshold and above >= 1

    reason = ""
    if not relevant:
        reason = f"Best retrieval score ({max_score:.3f}) is below threshold ({threshold}). Query may be off-topic."

    return {
        "relevant": relevant,
        "reason": reason,
        "max_score": round(max_score, 4),
        "avg_score": round(avg_score, 4),
        "above_threshold": above,
        "threshold": threshold,
    }
