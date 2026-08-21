"""
Vector Store — FAISS index for fast similarity search.
"""
import pickle
import logging
import numpy as np
import faiss
from pathlib import Path
from typing import Optional
from app.config import FAISS_INDEX_PATH, CHUNKS_META_PATH, EMBEDDING_DIMENSION
from app.rag.chunker import Chunk

logger = logging.getLogger("voxrag.vector_store")

# Singleton FAISS index and metadata
_index: Optional[faiss.Index] = None
_chunks_meta: Optional[list[dict]] = None


def build_index(chunks: list[Chunk], embeddings: np.ndarray) -> None:
    """Build FAISS index from chunk embeddings and persist to disk."""
    global _index, _chunks_meta

    n, dim = embeddings.shape
    logger.info(f"Building FAISS index: {n} vectors, {dim} dimensions")

    # Use IndexFlatIP (Inner Product) — with normalized vectors this equals cosine similarity
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings.astype(np.float32))

    # Store chunk metadata alongside
    meta = [chunk.to_dict() for chunk in chunks]

    # Persist to disk
    FAISS_INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(FAISS_INDEX_PATH))

    with open(CHUNKS_META_PATH, "wb") as f:
        pickle.dump(meta, f)

    _index = index
    _chunks_meta = meta
    logger.info(f"FAISS index saved: {FAISS_INDEX_PATH} ({n} vectors)")


def load_index() -> bool:
    """Load FAISS index and metadata from disk. Returns True if successful."""
    global _index, _chunks_meta

    if not FAISS_INDEX_PATH.exists() or not CHUNKS_META_PATH.exists():
        logger.warning("FAISS index not found on disk. Run: python scripts/build_index.py")
        return False

    try:
        _index = faiss.read_index(str(FAISS_INDEX_PATH))
        with open(CHUNKS_META_PATH, "rb") as f:
            _chunks_meta = pickle.load(f)
        logger.info(f"FAISS index loaded: {_index.ntotal} vectors")
        return True
    except Exception as e:
        logger.error(f"Failed to load FAISS index: {e}")
        return False


def is_index_ready() -> bool:
    """Check if the index is loaded and ready for queries."""
    return _index is not None and _chunks_meta is not None


def search(query_embedding: np.ndarray, top_k: int = 5) -> list[dict]:
    """
    Search the FAISS index for the top-K most similar chunks.
    Returns list of dicts with chunk metadata + similarity score.
    """
    if not is_index_ready():
        raise RuntimeError("FAISS index not loaded. Call load_index() first.")

    # Ensure correct shape
    if query_embedding.ndim == 1:
        query_embedding = query_embedding.reshape(1, -1)

    scores, indices = _index.search(query_embedding.astype(np.float32), top_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < 0 or idx >= len(_chunks_meta):
            continue
        result = dict(_chunks_meta[idx])
        result["similarity_score"] = float(score)
        results.append(result)

    return results


def get_index_stats() -> dict:
    """Return stats about the loaded index."""
    if not is_index_ready():
        return {"loaded": False, "total_vectors": 0}
    return {
        "loaded": True,
        "total_vectors": _index.ntotal,
        "total_chunks": len(_chunks_meta),
        "dimension": _index.d,
    }
