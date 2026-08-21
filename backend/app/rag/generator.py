"""
Generator — LLM-powered answer generation with grounded RAG prompt.
Supports: OpenAI, Groq, Gemini, and local extractive fallback.
"""
import time
import logging
import re
from typing import Optional
from app.config import (
    LLM_PROVIDER, LLM_MODEL, LLM_API_KEY, LLM_BASE_URL,
    LLM_TEMPERATURE, LLM_MAX_TOKENS, LLM_TIMEOUT, MIN_RETRIEVAL_SCORE
)

logger = logging.getLogger("voxrag.generator")

# Grounded RAG system prompt
SYSTEM_PROMPT = """You are VoxRAG, a grounded retrieval assistant.

STRICT RULES:
1. Answer using ONLY the provided retrieved context below.
2. If the context does not contain enough information to answer the question, say: "I don't have enough information in the knowledge base to answer that question."
3. Do NOT invent facts or make claims not directly supported by the context.
4. Do NOT use prior knowledge — only use what's in the context.
5. Keep answers concise but informative.
6. If multiple context passages are relevant, synthesize them into a coherent answer.
7. Reference which passages support your answer when possible."""

USER_PROMPT_TEMPLATE = """RETRIEVED CONTEXT:
{context}

QUESTION: {question}

Provide a grounded answer based ONLY on the context above."""


def _build_context(chunks: list[dict]) -> str:
    """Build context string from retrieved chunks."""
    parts = []
    for i, chunk in enumerate(chunks, 1):
        score = chunk.get("similarity_score", 0)
        doc_id = chunk.get("document_id", "unknown")
        text = chunk.get("text", "")
        parts.append(f"[Passage {i} | DocID: {doc_id} | Score: {score:.3f}]\n{text}")
    return "\n\n".join(parts)


def _get_provider_config() -> dict:
    """Get the API configuration based on LLM_PROVIDER."""
    configs = {
        "openai": {
            "base_url": LLM_BASE_URL or "https://api.openai.com/v1",
            "model": LLM_MODEL or "gpt-3.5-turbo",
        },
        "groq": {
            "base_url": LLM_BASE_URL or "https://api.groq.com/openai/v1",
            "model": LLM_MODEL or "llama-3.1-8b-instant",
        },
        "gemini": {
            "base_url": LLM_BASE_URL or "https://generativelanguage.googleapis.com/v1beta/openai",
            "model": LLM_MODEL or "gemini-2.0-flash",
        },
    }
    return configs.get(LLM_PROVIDER, configs["groq"])


def generate_answer(query: str, chunks: list[dict]) -> dict:
    """
    Generate a grounded answer using retrieved chunks.
    Returns structured result with answer, confidence, and grounding info.
    """
    start = time.perf_counter()

    # Filter chunks above minimum score
    relevant_chunks = [c for c in chunks if c.get("similarity_score", 0) >= MIN_RETRIEVAL_SCORE]

    if not relevant_chunks:
        elapsed = (time.perf_counter() - start) * 1000
        return {
            "answer": "I couldn't find sufficient information in the knowledge base to answer that question. The retrieved passages did not meet the relevance threshold.",
            "sources": [],
            "retrieval_confidence": 0.0,
            "grounded": False,
            "generation_ms": round(elapsed, 2),
            "model": LLM_MODEL,
            "provider": LLM_PROVIDER,
        }

    context = _build_context(relevant_chunks)
    avg_score = sum(c.get("similarity_score", 0) for c in relevant_chunks) / len(relevant_chunks)

    # Try LLM generation if API key is configured
    if LLM_API_KEY and LLM_PROVIDER != "local":
        try:
            answer = _call_llm(query, context)
        except Exception as e:
            logger.error(f"LLM call failed: {e}. Falling back to extractive mode.")
            answer = _extractive_fallback(query, relevant_chunks)
    else:
        logger.info("No LLM API key configured. Using extractive fallback.")
        answer = _extractive_fallback(query, relevant_chunks)

    elapsed = (time.perf_counter() - start) * 1000

    sources = []
    for c in relevant_chunks:
        sources.append({
            "document_id": c.get("document_id", ""),
            "text": c.get("text", "")[:300],
            "similarity_score": round(c.get("similarity_score", 0), 4),
            "chunk_id": c.get("chunk_id", ""),
            "metadata": c.get("metadata", {}),
        })

    return {
        "answer": answer,
        "sources": sources,
        "retrieval_confidence": round(avg_score, 4),
        "grounded": True,
        "generation_ms": round(elapsed, 2),
        "model": LLM_MODEL,
        "provider": LLM_PROVIDER,
    }


_client_cache = {}

def _get_llm_client(api_key: str, base_url: str, timeout: float):
    """Get or create cached OpenAI client instance for connection pooling."""
    from openai import OpenAI
    cache_key = (api_key, base_url, timeout)
    if cache_key not in _client_cache:
        logger.info(f"Creating new cached OpenAI client for endpoint {base_url}")
        _client_cache[cache_key] = OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
        )
    return _client_cache[cache_key]


def _call_llm(query: str, context: str) -> str:
    """Call LLM API using OpenAI-compatible interface with retries."""
    import time
    from openai import RateLimitError, APIConnectionError, APITimeoutError, InternalServerError

    config = _get_provider_config()

    client = _get_llm_client(
        api_key=LLM_API_KEY,
        base_url=config["base_url"],
        timeout=LLM_TIMEOUT,
    )

    user_message = USER_PROMPT_TEMPLATE.format(context=context, question=query)

    max_attempts = 3
    backoff = 1.0

    for attempt in range(1, max_attempts + 1):
        try:
            response = client.chat.completions.create(
                model=config["model"],
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message},
                ],
                temperature=LLM_TEMPERATURE,
                max_tokens=LLM_MAX_TOKENS,
            )
            return response.choices[0].message.content.strip()
        except (RateLimitError, APIConnectionError, APITimeoutError, InternalServerError) as e:
            logger.warning(f"LLM API transient error on attempt {attempt}/{max_attempts}: {e}")
            if attempt == max_attempts:
                raise
            time.sleep(backoff)


def _extractive_fallback(query: str, chunks: list[dict]) -> str:
    """
    Extractive fallback when no LLM API is available.
    Selects and returns the most relevant passage text directly.
    """
    if not chunks:
        return "No relevant information found."

    # Sort by score descending
    sorted_chunks = sorted(chunks, key=lambda c: c.get("similarity_score", 0), reverse=True)

    parts = []
    for i, chunk in enumerate(sorted_chunks[:3]):
        text = chunk.get("text", "").strip()
        score = chunk.get("similarity_score", 0)
        if text:
            parts.append(f"Based on the knowledge base (relevance: {score:.1%}):\n{text}")

    if not parts:
        return "No relevant information found in the knowledge base."

    return "\n\n".join(parts) + "\n\n[Note: This is an extractive answer from the most relevant passages. Configure an LLM API key for synthesized answers.]"
