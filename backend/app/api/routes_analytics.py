"""Analytics routes."""
from fastapi import APIRouter
from app.analytics.latency import get_analytics

router = APIRouter(prefix="/api", tags=["analytics"])


@router.get("/analytics")
async def analytics():
    return get_analytics()
