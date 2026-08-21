"""Query routes — text and voice-query endpoints."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.orchestration.pipeline import run_pipeline
from app.rag.vector_store import is_index_ready

router = APIRouter(prefix="/api", tags=["query"])


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=2000)


@router.post("/query")
async def query(req: QueryRequest):
    if not is_index_ready():
        raise HTTPException(503, "Vector index not loaded. Run build_index.py first.")
    result = await run_pipeline(req.query)
    return result


@router.post("/voice-query")
async def voice_query(req: QueryRequest):
    """Same as /query but semantically indicates it came from voice transcription."""
    if not is_index_ready():
        raise HTTPException(503, "Vector index not loaded. Run build_index.py first.")
    result = await run_pipeline(req.query)
    return result
