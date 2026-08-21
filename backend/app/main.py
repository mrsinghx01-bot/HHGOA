"""
VoxRAG — FastAPI Application Entry Point.
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import CORS_ORIGINS, DEBUG
from app.rag.vector_store import load_index, is_index_ready
from app.api.routes_health import router as health_router
from app.api.routes_query import router as query_router
from app.api.routes_voice import router as voice_router
from app.api.routes_analytics import router as analytics_router

# Configure logging
logging.basicConfig(
    level=logging.INFO if not DEBUG else logging.DEBUG,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("voxrag")


def _build_index_background():
    """Build the FAISS index in a background thread so the HTTP server starts immediately."""
    import os
    try:
        from app.rag.loader import load_and_process_dataset, load_processed_documents, _generate_fallback_dataset
        from app.rag.chunker import chunk_documents
        from app.rag.embeddings import embed_texts
        from app.rag.vector_store import build_index, load_index as reload_index
        from app.config import PROCESSED_FILE

        use_fallback = os.getenv("USE_FALLBACK_DATASET", "false").lower() == "true"

        if use_fallback:
            logger.info("📦 USE_FALLBACK_DATASET=true — using built-in corpus (low-memory mode)")
            docs = _generate_fallback_dataset(50)
        elif PROCESSED_FILE.exists():
            logger.info("📂 Using existing processed documents...")
            docs = load_processed_documents()
        else:
            logger.info("📥 Downloading dataset from HuggingFace...")
            docs = load_and_process_dataset()

        logger.info(f"📄 Loaded {len(docs)} documents. Chunking...")
        chunks = chunk_documents(docs)

        logger.info(f"🔢 Embedding {len(chunks)} chunks...")
        texts = [c.text for c in chunks]
        embeddings = embed_texts(texts, batch_size=32, show_progress=False)

        logger.info("💾 Building and saving FAISS index...")
        build_index(chunks, embeddings)

        reload_index()
        logger.info("✅ FAISS index built and loaded successfully")
    except Exception as e:
        logger.error(f"❌ Failed to auto-build index: {e}. Queries will use extractive fallback.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: bind port immediately, build index in background thread."""
    logger.info("🚀 VoxRAG starting up...")
    loaded = load_index()
    if loaded:
        logger.info("✅ FAISS index loaded successfully")
    else:
        # Launch index build in a daemon thread — server starts instantly
        import threading
        logger.warning("⚠️  FAISS index not found. Building in background thread...")
        t = threading.Thread(target=_build_index_background, daemon=True)
        t.start()
    yield
    logger.info("VoxRAG shutting down.")


app = FastAPI(
    title="VoxRAG",
    description="Voice-Enabled Retrieval-Augmented Generation System",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router)
app.include_router(query_router)
app.include_router(voice_router)
app.include_router(analytics_router)


# Global error handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"},
    )


@app.get("/")
async def root():
    return {
        "service": "VoxRAG",
        "version": "1.0.0",
        "description": "Voice-Enabled RAG System",
        "docs": "/docs",
        "health": "/api/health",
    }
