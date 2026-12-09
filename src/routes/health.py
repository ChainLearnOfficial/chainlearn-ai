"""Health check endpoint."""

from fastapi import APIRouter

from src.config import settings
from src.knowledge.vectorstore import get_vectorstore

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check():
    """Return service health status without external API calls.

    Returns:
        JSON object with service status, version, and knowledge base info.
    """
    kb_loaded = False
    kb_chunks = 0
    try:
        store = get_vectorstore()
        kb_loaded = not store.is_empty()
        kb_chunks = store.count
    except Exception:
        kb_loaded = False
        kb_chunks = 0

    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": "0.1.0",
        "knowledge_base": {
            "loaded": kb_loaded,
            "chunks": kb_chunks,
        },
    }
