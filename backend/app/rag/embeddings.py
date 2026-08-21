"""
Embeddings — Sentence Transformer model wrapper for encoding text to vectors.
"""
import logging
import numpy as np
from typing import Optional
from app.config import EMBEDDING_MODEL

logger = logging.getLogger("voxrag.embeddings")

# Singleton model instance — loaded once, reused for all queries
_model = None


def get_model():
    """Load the embedding model (singleton pattern for performance)."""
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        logger.info(f"Loading embedding model: {EMBEDDING_MODEL}")
        _model = SentenceTransformer(EMBEDDING_MODEL)
        logger.info(f"Embedding model loaded. Dimension: {_model.get_sentence_embedding_dimension()}")
    return _model


def embed_texts(texts: list[str], batch_size: int = 64, show_progress: bool = False) -> np.ndarray:
    """
    Embed a list of texts into dense vectors.
    Returns numpy array of shape (n_texts, embedding_dim).
    """
    model = get_model()
    embeddings = model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=show_progress,
        normalize_embeddings=True,  # L2 normalize for cosine similarity via dot product
        convert_to_numpy=True,
    )
    return embeddings


def embed_query(query: str) -> np.ndarray:
    """Embed a single query string. Returns (1, embedding_dim) array."""
    model = get_model()
    embedding = model.encode(
        [query],
        normalize_embeddings=True,
        convert_to_numpy=True,
    )
    return embedding


def get_dimension() -> int:
    """Get the embedding dimension."""
    model = get_model()
    return model.get_sentence_embedding_dimension()
