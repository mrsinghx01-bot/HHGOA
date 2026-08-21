"""
VoxRAG Configuration — All settings loaded from environment variables.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# ── Paths ──────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
# Store data inside backend/ so it works on all platforms (Render, Railway, etc.)
DATA_DIR = BASE_DIR / "data"
INDEX_DIR = DATA_DIR / "index"
PROCESSED_DIR = DATA_DIR / "processed"

# Ensure directories exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
INDEX_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# ── Dataset ────────────────────────────────────────────────────────────
DATASET_NAME = os.getenv("DATASET_NAME", "ai4bharat/MSMARCO-XI")
DATASET_SUBSET = os.getenv("DATASET_SUBSET", "english")
DATASET_SPLIT = os.getenv("DATASET_SPLIT", "train")
DATASET_LIMIT = int(os.getenv("DATASET_LIMIT", "5000"))
PROCESSED_FILE = PROCESSED_DIR / "documents.jsonl"

# ── Chunking ───────────────────────────────────────────────────────────
CHUNKING_STRATEGY = os.getenv("CHUNKING_STRATEGY", "semantic")  # semantic | recursive | adaptive
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "300"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))
MIN_CHUNK_SIZE = int(os.getenv("MIN_CHUNK_SIZE", "50"))

# ── Embeddings ─────────────────────────────────────────────────────────
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
EMBEDDING_DIMENSION = int(os.getenv("EMBEDDING_DIMENSION", "384"))

# ── Vector Store ───────────────────────────────────────────────────────
FAISS_INDEX_PATH = INDEX_DIR / "faiss.index"
CHUNKS_META_PATH = INDEX_DIR / "chunks_meta.pkl"
TOP_K = int(os.getenv("TOP_K", "5"))
MIN_RETRIEVAL_SCORE = float(os.getenv("MIN_RETRIEVAL_SCORE", "0.25"))

# ── LLM ────────────────────────────────────────────────────────────────
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")  # openai | groq | gemini | local
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.1-8b-instant")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.1"))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "512"))
LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "30"))

# ── Speech (Sarvam AI) ────────────────────────────────────────────────
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "")
SARVAM_STT_URL = os.getenv("SARVAM_STT_URL", "https://api.sarvam.ai/speech-to-text-translate")
SARVAM_LANGUAGE = os.getenv("SARVAM_LANGUAGE", "en-IN")
SARVAM_MODEL = os.getenv("SARVAM_MODEL", "saaras:v2.5")
MAX_AUDIO_SIZE_MB = int(os.getenv("MAX_AUDIO_SIZE_MB", "10"))

# ── Guardrails ─────────────────────────────────────────────────────────
SAFETY_ENABLED = os.getenv("SAFETY_ENABLED", "true").lower() == "true"
GROUNDING_ENABLED = os.getenv("GROUNDING_ENABLED", "true").lower() == "true"
RELEVANCE_THRESHOLD = float(os.getenv("RELEVANCE_THRESHOLD", "0.20"))
GROUNDING_THRESHOLD = float(os.getenv("GROUNDING_THRESHOLD", "0.30"))

# ── Server ─────────────────────────────────────────────────────────────
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173").split(",")
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
DEBUG = os.getenv("DEBUG", "true").lower() == "true"

# ── Analytics ──────────────────────────────────────────────────────────
ANALYTICS_FILE = DATA_DIR / "analytics.jsonl"
BENCHMARK_RESULTS_FILE = DATA_DIR / "benchmark_results.json"

# ── Demo Mode ──────────────────────────────────────────────────────────
def is_demo_mode() -> bool:
    """Demo mode is active when LLM API key is not configured."""
    return not bool(LLM_API_KEY)

def get_system_status() -> dict:
    """Return status of all system components."""
    index_exists = FAISS_INDEX_PATH.exists() and CHUNKS_META_PATH.exists()
    dataset_exists = PROCESSED_FILE.exists()
    return {
        "index_ready": index_exists,
        "dataset_ready": dataset_exists,
        "llm_configured": bool(LLM_API_KEY),
        "stt_configured": bool(SARVAM_API_KEY),
        "demo_mode": is_demo_mode(),
        "llm_provider": LLM_PROVIDER,
        "llm_model": LLM_MODEL,
        "embedding_model": EMBEDDING_MODEL,
        "chunking_strategy": CHUNKING_STRATEGY,
        "top_k": TOP_K,
        "dataset_name": DATASET_NAME,
    }
