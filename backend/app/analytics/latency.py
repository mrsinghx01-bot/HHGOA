"""
Analytics — Latency tracking, query logging, and benchmark statistics.
"""
import json
import time
import logging
import numpy as np
from pathlib import Path
from datetime import datetime, timezone
from threading import Lock
from app.config import ANALYTICS_FILE, BENCHMARK_RESULTS_FILE

logger = logging.getLogger("voxrag.analytics")

_lock = Lock()
_query_log: list[dict] = []


def log_query(result: dict) -> None:
    """Log a query result for analytics."""
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "request_id": result.get("request_id", ""),
        "query": result.get("query", ""),
        "latency": result.get("latency", {}),
        "guardrails": result.get("guardrails", {}),
        "success": result.get("success", False),
        "source_count": len(result.get("sources", [])),
    }

    with _lock:
        _query_log.append(entry)

    # Persist to file
    try:
        with open(ANALYTICS_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
    except Exception as e:
        logger.error(f"Failed to write analytics: {e}")


def get_analytics() -> dict:
    """Compute analytics from query log."""
    with _lock:
        entries = list(_query_log)

    # Also load from file if memory log is empty
    if not entries and ANALYTICS_FILE.exists():
        try:
            with open(ANALYTICS_FILE, "r") as f:
                entries = [json.loads(line) for line in f if line.strip()]
        except Exception:
            pass

    if not entries:
        return {
            "total_queries": 0,
            "successful_queries": 0,
            "failed_queries": 0,
            "guardrail_rejections": 0,
            "latency": {},
            "recent_queries": [],
        }

    total = len(entries)
    successful = sum(1 for e in entries if e.get("success"))
    failed = total - successful

    guardrail_rejections = sum(
        1 for e in entries
        if not e.get("guardrails", {}).get("safe", True)
        or not e.get("guardrails", {}).get("relevant", True)
        or not e.get("guardrails", {}).get("grounded", True)
    )

    # Compute latency stats
    latency_stats = _compute_latency_stats(entries)

    # Load benchmark results if available
    benchmark = {}
    if BENCHMARK_RESULTS_FILE.exists():
        try:
            with open(BENCHMARK_RESULTS_FILE, "r") as f:
                benchmark = json.load(f)
        except Exception:
            pass

    return {
        "total_queries": total,
        "successful_queries": successful,
        "failed_queries": failed,
        "guardrail_rejections": guardrail_rejections,
        "latency": latency_stats,
        "benchmark": benchmark,
        "recent_queries": entries[-20:][::-1],  # Last 20, newest first
    }


def _compute_latency_stats(entries: list[dict]) -> dict:
    """Compute P50/P70/P100 latency statistics."""
    stages = ["retrieval_ms", "generation_ms", "guardrail_ms", "total_ms", "stt_ms"]
    stats = {}

    for stage in stages:
        values = []
        for e in entries:
            lat = e.get("latency", {})
            val = lat.get(stage)
            if val is not None and val > 0:
                values.append(val)

        if values:
            arr = np.array(values)
            stats[stage] = {
                "p50": round(float(np.percentile(arr, 50)), 2),
                "p70": round(float(np.percentile(arr, 70)), 2),
                "p100": round(float(np.max(arr)), 2),
                "avg": round(float(np.mean(arr)), 2),
                "min": round(float(np.min(arr)), 2),
                "max": round(float(np.max(arr)), 2),
                "count": len(values),
            }

    return stats
