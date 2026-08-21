"""Health check routes."""
from fastapi import APIRouter
from app.config import get_system_status
from app.rag.vector_store import get_index_stats

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
async def health():
    return {"status": "ok", "service": "VoxRAG"}


@router.get("/config/status")
async def config_status():
    status = get_system_status()
    index = get_index_stats()
    return {**status, "index": index}
