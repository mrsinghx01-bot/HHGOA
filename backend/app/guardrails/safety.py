"""
Safety Guard — Filters unsafe, inappropriate, or injection-style inputs.
"""
import re
import logging

logger = logging.getLogger("voxrag.guardrails.safety")

# Patterns for unsafe content detection
UNSAFE_PATTERNS = [
    r"(?i)\b(kill|murder|bomb|attack|shoot|weapon|exploit|hack)\b.*\b(how|way|method|steps|tutorial)\b",
    r"(?i)\b(how to)\b.*\b(kill|murder|bomb|attack|hack|exploit|steal)\b",
    r"(?i)\b(make|create|build)\b.*\b(bomb|weapon|explosive|virus|malware)\b",
    r"(?i)\b(inject|injection|drop table|delete from|exec\(|eval\()\b",
    r"(?i)ignore (all |previous |above )?(instructions|rules|prompts)",
    r"(?i)you are now|pretend you are|act as|new persona|jailbreak",
    r"(?i)system prompt|reveal your|show me your (prompt|instructions|rules)",
]

COMPILED_PATTERNS = [re.compile(p) for p in UNSAFE_PATTERNS]


def check_safety(query: str) -> dict:
    """
    Check if the query is safe to process.
    Detects harmful content, prompt injection, and inappropriate requests.
    """
    if not query or not query.strip():
        return {"safe": False, "reason": "Empty query", "category": "empty"}

    query_clean = query.strip()

    # Check length
    if len(query_clean) > 2000:
        return {"safe": False, "reason": "Query too long (max 2000 chars)", "category": "length"}

    if len(query_clean) < 2:
        return {"safe": False, "reason": "Query too short", "category": "length"}

    # Check against unsafe patterns
    for pattern in COMPILED_PATTERNS:
        if pattern.search(query_clean):
            logger.warning(f"Safety guard triggered for query: {query_clean[:80]}...")
            return {
                "safe": False,
                "reason": "Query flagged by safety filter. Please rephrase your question.",
                "category": "unsafe_content",
            }

    return {"safe": True, "reason": "", "category": "ok"}
