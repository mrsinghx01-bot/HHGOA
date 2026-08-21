"""
Benchmark — Runs retrieval/generation queries and measures P50/P70/P100 latency.
Usage: python scripts/benchmark.py
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging, asyncio
import numpy as np
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")

from app.config import BENCHMARK_RESULTS_FILE, DATA_DIR
from app.rag.vector_store import load_index, is_index_ready
from app.orchestration.pipeline import run_pipeline

# Representative test queries for benchmarking
BENCHMARK_QUERIES = [
    "What is the capital of France?",
    "How does photosynthesis work?",
    "What are the symptoms of diabetes?",
    "Who invented the telephone?",
    "What is machine learning?",
    "How do vaccines work?",
    "What causes earthquakes?",
    "What is the speed of light?",
    "How does the internet work?",
    "What is DNA?",
    "What are the planets in our solar system?",
    "How do airplanes fly?",
    "What is climate change?",
    "How does electricity work?",
    "What is artificial intelligence?",
    "What are antibiotics?",
    "How do computers work?",
    "What is the water cycle?",
    "What causes cancer?",
    "How does GPS work?",
    "What is quantum computing?",
    "How do black holes form?",
    "What is blockchain technology?",
    "How does the human brain work?",
    "What is renewable energy?",
    "What causes inflation?",
    "How do electric cars work?",
    "What is the greenhouse effect?",
    "How does radar work?",
    "What is nuclear energy?",
    "Who wrote Romeo and Juliet?",
    "What is the theory of relativity?",
    "How do magnets work?",
    "What is the immune system?",
    "How do satellites orbit Earth?",
    "What is cryptocurrency?",
    "How does sound travel?",
    "What is evolution?",
    "How do solar panels work?",
    "What is the periodic table?",
    "How does memory work?",
    "What is gravity?",
    "How do telescopes work?",
    "What is the ozone layer?",
    "How does digestion work?",
    "What is a supernova?",
    "How do batteries work?",
    "What is photovoltaic energy?",
    "How does WiFi work?",
    "What is stem cell research?",
]


async def run_benchmark():
    print("===============================================")
    print("  VoxRAG - Benchmark Suite")
    print("===============================================")
    print(f"  Queries: {len(BENCHMARK_QUERIES)}")
    print("===============================================\n")

    if not is_index_ready():
        print("Loading FAISS index...")
        if not load_index():
            print("[ERROR] Index not found. Run build_index.py first.")
            return

    results = []
    successful = 0
    failed = 0

    for i, query in enumerate(BENCHMARK_QUERIES):
        try:
            result = await run_pipeline(query)
            latency = result.get("latency", {})
            success = result.get("success", False)

            results.append({
                "query": query,
                "success": success,
                "retrieval_ms": latency.get("retrieval_ms", 0),
                "generation_ms": latency.get("generation_ms", 0),
                "guardrail_ms": latency.get("guardrail_ms", 0),
                "total_ms": latency.get("total_ms", 0),
            })

            if success:
                successful += 1
            else:
                failed += 1

            status = "[OK]" if success else "[FAIL]"
            print(f"  [{i+1:2d}/{len(BENCHMARK_QUERIES)}] {status} {latency.get('total_ms', 0):7.1f}ms | {query[:50]}")

        except Exception as e:
            failed += 1
            results.append({"query": query, "success": False, "error": str(e), "total_ms": 0})
            print(f"  [{i+1:2d}/{len(BENCHMARK_QUERIES)}] [ERROR]: {str(e)[:60]}")

    # Compute statistics
    def percentile_stats(values):
        if not values:
            return {"p50": 0, "p70": 0, "p100": 0, "avg": 0, "min": 0, "max": 0}
        arr = np.array(values)
        return {
            "p50": round(float(np.percentile(arr, 50)), 2),
            "p70": round(float(np.percentile(arr, 70)), 2),
            "p100": round(float(np.max(arr)), 2),
            "avg": round(float(np.mean(arr)), 2),
            "min": round(float(np.min(arr)), 2),
            "max": round(float(np.max(arr)), 2),
        }

    retrieval_times = [r["retrieval_ms"] for r in results if r.get("retrieval_ms", 0) > 0]
    generation_times = [r["generation_ms"] for r in results if r.get("generation_ms", 0) > 0]
    guardrail_times = [r["guardrail_ms"] for r in results if r.get("guardrail_ms", 0) > 0]
    total_times = [r["total_ms"] for r in results if r.get("total_ms", 0) > 0]

    benchmark = {
        "total_queries": len(BENCHMARK_QUERIES),
        "successful": successful,
        "failed": failed,
        "retrieval": percentile_stats(retrieval_times),
        "generation": percentile_stats(generation_times),
        "guardrail": percentile_stats(guardrail_times),
        "total_rag": percentile_stats(total_times),
        "raw_results": results,
    }

    # Save results
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(BENCHMARK_RESULTS_FILE, "w") as f:
        json.dump(benchmark, f, indent=2)

    csv_path = DATA_DIR / "benchmark_results.csv"
    with open(csv_path, "w") as f:
        f.write("query,success,retrieval_ms,generation_ms,guardrail_ms,total_ms\n")
        for r in results:
            q = r["query"].replace(",", ";")
            f.write(f'"{q}",{r.get("success",False)},{r.get("retrieval_ms",0)},{r.get("generation_ms",0)},{r.get("guardrail_ms",0)},{r.get("total_ms",0)}\n')

    # Print summary
    print("\n===============================================")
    print("  BENCHMARK RESULTS")
    print("===============================================")
    print(f"  Total:      {len(BENCHMARK_QUERIES)}")
    print(f"  Successful: {successful}")
    print(f"  Failed:     {failed}")
    print("-----------------------------------------------")
    for stage, label in [("retrieval", "Retrieval"), ("generation", "Generation"), ("guardrail", "Guardrail"), ("total_rag", "Total RAG")]:
        s = benchmark[stage]
        if s["p50"] > 0:
            print(f"  {label:12s}  P50: {s['p50']:7.1f}ms  P70: {s['p70']:7.1f}ms  P100: {s['p100']:7.1f}ms  Avg: {s['avg']:7.1f}ms")
    print("===============================================")
    print(f"  Saved to: {BENCHMARK_RESULTS_FILE}")
    print(f"  CSV:      {csv_path}")


if __name__ == "__main__":
    asyncio.run(run_benchmark())
