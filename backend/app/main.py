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


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: load FAISS index. Shutdown: cleanup."""
    logger.info("🚀 VoxRAG starting up...")
    loaded = load_index()
    if loaded:
        logger.info("✅ FAISS index loaded successfully")
    else:
        logger.warning("⚠️  FAISS index not found. Run: python scripts/build_index.py")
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
