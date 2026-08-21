"""
Advanced Chunking — Multiple configurable strategies for document chunking.

Strategies:
  - semantic:   Splits at sentence boundaries, preserving semantic coherence
  - recursive:  Recursively splits by paragraph → sentence → character with overlap
  - adaptive:   Dynamically adjusts chunk size based on content density
"""
import re
import uuid
import logging
from dataclasses import dataclass, field, asdict
from typing import Optional
from app.config import CHUNKING_STRATEGY, CHUNK_SIZE, CHUNK_OVERLAP, MIN_CHUNK_SIZE

logger = logging.getLogger("voxrag.chunker")

# ── Sentence splitting regex ───────────────────────────────────────────
SENTENCE_PATTERN = re.compile(r'(?<=[.!?])\s+(?=[A-Z])|(?<=\n)\s*(?=\S)')
PARAGRAPH_PATTERN = re.compile(r'\n\s*\n')


@dataclass
class Chunk:
    chunk_id: str
    document_id: str
    text: str
    metadata: dict = field(default_factory=dict)
    source: str = ""
    strategy: str = ""
    char_count: int = 0

    def to_dict(self) -> dict:
        return asdict(self)


def split_sentences(text: str) -> list[str]:
    """Split text into sentences using regex boundaries."""
    sentences = SENTENCE_PATTERN.split(text)
    return [s.strip() for s in sentences if s.strip()]


def split_paragraphs(text: str) -> list[str]:
    """Split text by paragraph breaks."""
    paragraphs = PARAGRAPH_PATTERN.split(text)
    return [p.strip() for p in paragraphs if p.strip()]


# ── Strategy: Semantic Chunking ────────────────────────────────────────

def chunk_semantic(text: str, doc_id: str, source: str, metadata: dict,
                   max_size: int = CHUNK_SIZE, min_size: int = MIN_CHUNK_SIZE) -> list[Chunk]:
    """
    Semantic-aware chunking: split at sentence boundaries,
    group sentences into chunks that respect semantic coherence.
    """
    sentences = split_sentences(text)
    if not sentences:
        sentences = [text]

    chunks = []
    current_text = ""

    for sentence in sentences:
        candidate = (current_text + " " + sentence).strip() if current_text else sentence

        if len(candidate) > max_size and current_text:
            # Current buffer is full, emit chunk
            chunks.append(_make_chunk(current_text, doc_id, source, metadata, "semantic"))
            current_text = sentence
        else:
            current_text = candidate

    # Emit remaining text
    if current_text and len(current_text) >= min_size:
        chunks.append(_make_chunk(current_text, doc_id, source, metadata, "semantic"))
    elif current_text and chunks:
        # Merge short tail into last chunk
        last = chunks[-1]
        chunks[-1] = _make_chunk(
            last.text + " " + current_text, doc_id, source, metadata, "semantic"
        )
        chunks[-1].chunk_id = last.chunk_id
    elif current_text:
        chunks.append(_make_chunk(current_text, doc_id, source, metadata, "semantic"))

    return chunks


# ── Strategy: Recursive Chunking ──────────────────────────────────────

def chunk_recursive(text: str, doc_id: str, source: str, metadata: dict,
                    max_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[Chunk]:
    """
    Recursive chunking: try paragraph splits first, then sentence splits,
    then character splits with overlap.
    """
    # Try paragraph-level splits first
    paragraphs = split_paragraphs(text)

    raw_chunks = []
    for para in paragraphs:
        if len(para) <= max_size:
            raw_chunks.append(para)
        else:
            # Split long paragraphs by sentences
            sentences = split_sentences(para)
            current = ""
            for sent in sentences:
                candidate = (current + " " + sent).strip() if current else sent
                if len(candidate) > max_size and current:
                    raw_chunks.append(current)
                    current = sent
                else:
                    current = candidate
            if current:
                raw_chunks.append(current)

    # Apply overlap between consecutive chunks
    chunks = []
    for i, chunk_text in enumerate(raw_chunks):
        if i > 0 and overlap > 0:
            prev_text = raw_chunks[i - 1]
            overlap_text = prev_text[-overlap:] if len(prev_text) > overlap else prev_text
            chunk_text = overlap_text + " " + chunk_text

        if len(chunk_text.strip()) >= MIN_CHUNK_SIZE:
            chunks.append(_make_chunk(chunk_text.strip(), doc_id, source, metadata, "recursive"))

    return chunks


# ── Strategy: Adaptive Chunking ───────────────────────────────────────

def chunk_adaptive(text: str, doc_id: str, source: str, metadata: dict,
                   base_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[Chunk]:
    """
    Adaptive chunking: adjusts chunk size based on content density.
    Dense text (many sentences) gets smaller chunks; sparse text gets larger.
    """
    sentences = split_sentences(text)
    if not sentences:
        return [_make_chunk(text, doc_id, source, metadata, "adaptive")]

    # Calculate density: avg sentence length
    avg_sent_len = sum(len(s) for s in sentences) / len(sentences) if sentences else base_size

    # Adjust chunk size: shorter sentences → smaller chunks (more granular)
    if avg_sent_len < 60:
        adjusted_size = int(base_size * 0.7)
    elif avg_sent_len > 150:
        adjusted_size = int(base_size * 1.3)
    else:
        adjusted_size = base_size

    # Group sentences into adaptive-sized chunks
    chunks = []
    current_text = ""

    for sentence in sentences:
        candidate = (current_text + " " + sentence).strip() if current_text else sentence

        if len(candidate) > adjusted_size and current_text:
            chunks.append(_make_chunk(current_text, doc_id, source, metadata, "adaptive"))
            # Apply overlap
            if overlap > 0:
                overlap_part = current_text[-overlap:] if len(current_text) > overlap else ""
                current_text = (overlap_part + " " + sentence).strip()
            else:
                current_text = sentence
        else:
            current_text = candidate

    if current_text and len(current_text) >= MIN_CHUNK_SIZE:
        chunks.append(_make_chunk(current_text, doc_id, source, metadata, "adaptive"))

    return chunks


# ── Helpers ────────────────────────────────────────────────────────────

def _make_chunk(text: str, doc_id: str, source: str, metadata: dict, strategy: str) -> Chunk:
    return Chunk(
        chunk_id=str(uuid.uuid4())[:12],
        document_id=doc_id,
        text=text.strip(),
        metadata=metadata,
        source=source,
        strategy=strategy,
        char_count=len(text.strip()),
    )


# ── Public API ─────────────────────────────────────────────────────────

STRATEGY_MAP = {
    "semantic": chunk_semantic,
    "recursive": chunk_recursive,
    "adaptive": chunk_adaptive,
}


def chunk_document(doc: dict, strategy: Optional[str] = None) -> list[Chunk]:
    """Chunk a single document using the configured strategy."""
    strategy = strategy or CHUNKING_STRATEGY
    fn = STRATEGY_MAP.get(strategy, chunk_semantic)

    text = doc.get("text", "")
    doc_id = doc.get("doc_id", "unknown")
    source = doc.get("source", "")
    title = doc.get("title", "")
    metadata = {"title": title, "doc_index": doc.get("index", 0)}

    if not text or len(text.strip()) < MIN_CHUNK_SIZE:
        return []

    return fn(text, doc_id, source, metadata)


def chunk_documents(documents: list[dict], strategy: Optional[str] = None) -> list[Chunk]:
    """Chunk a list of documents."""
    strategy = strategy or CHUNKING_STRATEGY
    logger.info(f"Chunking {len(documents)} documents with strategy: {strategy}")

    all_chunks = []
    for doc in documents:
        chunks = chunk_document(doc, strategy)
        all_chunks.extend(chunks)

    logger.info(f"Generated {len(all_chunks)} chunks")
    return all_chunks
