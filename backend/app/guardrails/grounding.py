"""
Grounding Check — Verifies the generated answer is supported by retrieved context.
"""
import logging
import re
from app.config import GROUNDING_THRESHOLD

logger = logging.getLogger("voxrag.guardrails.grounding")


def check_grounding(answer: str, chunks: list[dict], threshold: float = None) -> dict:
    """
    Verify that the generated answer is grounded in the retrieved context.
    Uses word overlap analysis between answer and context passages.
    """
    threshold = threshold or GROUNDING_THRESHOLD

    if not answer or not chunks:
        return {"grounded": False, "reason": "Empty answer or no context", "score": 0.0}

    # Extract answer words (lowered, stripped of punctuation)
    answer_words = set(_tokenize(answer.lower()))

    # Collect all context words
    context_texts = " ".join(c.get("text", "") for c in chunks)
    context_words = set(_tokenize(context_texts.lower()))

    if not answer_words:
        return {"grounded": False, "reason": "Answer has no content words", "score": 0.0}

    # Calculate overlap
    overlap = answer_words & context_words
    coverage = len(overlap) / len(answer_words) if answer_words else 0.0

    # Check for hedging phrases that indicate the model is being honest about lack of info
    hedge_phrases = [
        "don't have enough information",
        "couldn't find sufficient",
        "not enough information",
        "no relevant information",
        "cannot answer",
        "knowledge base does not contain",
    ]
    is_hedge = any(p in answer.lower() for p in hedge_phrases)

    grounded = coverage >= threshold or is_hedge

    reason = ""
    if not grounded:
        reason = f"Answer coverage ({coverage:.1%}) is below grounding threshold ({threshold:.1%}). Answer may contain unsupported claims."

    return {
        "grounded": grounded,
        "score": round(coverage, 4),
        "threshold": threshold,
        "reason": reason,
        "is_hedge": is_hedge,
        "overlap_words": len(overlap),
        "answer_words": len(answer_words),
    }


def _tokenize(text: str) -> list[str]:
    """Simple word tokenization, filtering stopwords and short words."""
    stopwords = {"the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
                 "have", "has", "had", "do", "does", "did", "will", "would", "could",
                 "should", "may", "might", "shall", "can", "to", "of", "in", "for",
                 "on", "with", "at", "by", "from", "as", "into", "through", "during",
                 "before", "after", "above", "below", "between", "and", "but", "or",
                 "not", "no", "nor", "so", "yet", "both", "either", "neither", "each",
                 "every", "all", "any", "few", "more", "most", "other", "some", "such",
                 "than", "too", "very", "just", "also", "about", "up", "out", "if",
                 "then", "that", "this", "these", "those", "it", "its", "i", "you",
                 "he", "she", "we", "they", "me", "him", "her", "us", "them", "my",
                 "your", "his", "our", "their", "what", "which", "who", "whom", "how",
                 "when", "where", "why", "there", "here", "only", "based"}
    words = re.findall(r'\b[a-z]{3,}\b', text)
    return [w for w in words if w not in stopwords]
