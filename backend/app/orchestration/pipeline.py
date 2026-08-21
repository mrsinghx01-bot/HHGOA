"""
Pipeline Orchestration — End-to-end RAG pipeline with structured stages.
"""
import time
import uuid
import logging
from typing import Optional
from app.guardrails.safety import check_safety
from app.guardrails.relevance import check_relevance
from app.guardrails.grounding import check_grounding
from app.rag.retriever import retrieve
from app.rag.generator import generate_answer
from app.analytics.latency import log_query

logger = logging.getLogger("voxrag.pipeline")


async def run_pipeline(query: str, stt_ms: float = 0.0) -> dict:
    """
    Execute the full RAG pipeline:
      1. Query Validation (safety)
      2. Retrieval
      3. Context Construction
      4. LLM Generation
      5. Grounding Check
      6. Final Response

    Returns structured pipeline result with timing for every stage.
    """
    request_id = str(uuid.uuid4())[:12]
    pipeline_start = time.perf_counter()

    result = {
        "request_id": request_id,
        "query": query,
        "answer": "",
        "sources": [],
        "latency": {
            "stt_ms": round(stt_ms, 2),
            "retrieval_ms": 0,
            "generation_ms": 0,
            "guardrail_ms": 0,
            "total_ms": 0,
        },
        "guardrails": {
            "safe": True,
            "grounded": True,
            "relevant": True,
        },
        "success": False,
    }

    try:
        # ── Stage 1: Safety Check ──────────────────────────────────
        safety_start = time.perf_counter()
        safety = check_safety(query)
        safety_ms = (time.perf_counter() - safety_start) * 1000

        if not safety["safe"]:
            result["guardrails"]["safe"] = False
            result["answer"] = safety["reason"]
            result["latency"]["guardrail_ms"] = round(safety_ms, 2)
            result["latency"]["total_ms"] = round((time.perf_counter() - pipeline_start) * 1000, 2)
            log_query(result)
            return result

        # ── Stage 2: Retrieval ─────────────────────────────────────
        retrieval_result = retrieve(query)
        result["latency"]["retrieval_ms"] = round(retrieval_result.latency_ms, 2)

        # ── Stage 3: Relevance Check ──────────────────────────────
        relevance_start = time.perf_counter()
        relevance = check_relevance(query, retrieval_result.chunks)
        relevance_ms = (time.perf_counter() - relevance_start) * 1000

        if not relevance["relevant"]:
            result["guardrails"]["relevant"] = False
            result["answer"] = (
                "I couldn't find sufficient information in the knowledge base to answer that question. "
                f"The best retrieval score was {relevance['max_score']:.3f}, "
                f"which is below the relevance threshold of {relevance['threshold']:.3f}."
            )
            result["sources"] = _format_sources(retrieval_result.chunks[:3])
            result["latency"]["guardrail_ms"] = round(safety_ms + relevance_ms, 2)
            result["latency"]["total_ms"] = round((time.perf_counter() - pipeline_start) * 1000, 2)
            log_query(result)
            return result

        # ── Stage 4: LLM Generation ───────────────────────────────
        gen_result = generate_answer(query, retrieval_result.chunks)
        result["latency"]["generation_ms"] = round(gen_result["generation_ms"], 2)
        result["answer"] = gen_result["answer"]
        result["sources"] = gen_result["sources"]

        # ── Stage 5: Grounding Check ──────────────────────────────
        grounding_start = time.perf_counter()
        grounding = check_grounding(gen_result["answer"], retrieval_result.chunks)
        result["guardrails"]["grounded"] = grounding["grounded"]
        grounding_ms = (time.perf_counter() - grounding_start) * 1000

        result["latency"]["guardrail_ms"] = round(safety_ms + relevance_ms + grounding_ms, 2)

        if not grounding["grounded"]:
            result["answer"] = (
                "⚠️ The generated answer may not be fully supported by the retrieved context. "
                f"Grounding score: {grounding['score']:.1%}\n\n"
                + result["answer"]
            )

        # ── Stage 6: Finalize ─────────────────────────────────────
        result["success"] = True
        result["retrieval_confidence"] = retrieval_result.avg_score
        result["model"] = gen_result.get("model", "")
        result["provider"] = gen_result.get("provider", "")

    except Exception as e:
        logger.error(f"Pipeline error: {e}", exc_info=True)
        result["answer"] = f"An error occurred while processing your query: {str(e)}"
        result["success"] = False

    # Final timing
    result["latency"]["total_ms"] = round((time.perf_counter() - pipeline_start) * 1000, 2)

    # Log for analytics
    log_query(result)

    return result


def _format_sources(chunks: list[dict]) -> list[dict]:
    """Format source chunks for API response."""
    return [
        {
            "document_id": c.get("document_id", ""),
            "text": c.get("text", "")[:300],
            "similarity_score": round(c.get("similarity_score", 0), 4),
            "chunk_id": c.get("chunk_id", ""),
            "metadata": c.get("metadata", {}),
        }
        for c in chunks
    ]
