"""
Build FAISS vector index from processed dataset.
Usage: python scripts/build_index.py
"""
import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(levelname)s: %(message)s")

from app.rag.loader import load_processed_documents
from app.rag.chunker import chunk_documents
from app.rag.embeddings import embed_texts
from app.rag.vector_store import build_index
from app.config import CHUNKING_STRATEGY, EMBEDDING_MODEL, FAISS_INDEX_PATH

if __name__ == "__main__":
    print("===============================================")
    print("  VoxRAG - Build Vector Index")
    print("===============================================")
    print(f"  Chunking: {CHUNKING_STRATEGY}")
    print(f"  Model:    {EMBEDDING_MODEL}")
    print(f"  Output:   {FAISS_INDEX_PATH}")
    print("===============================================")

    # Step 1: Load processed documents
    print("\n[INFO] Loading processed documents...")
    t0 = time.time()
    docs = load_processed_documents()
    print(f"   Loaded {len(docs)} documents ({time.time()-t0:.1f}s)")

    # Step 2: Chunk documents
    print(f"\n[INFO] Chunking with strategy: {CHUNKING_STRATEGY}...")
    t0 = time.time()
    chunks = chunk_documents(docs)
    print(f"   Created {len(chunks)} chunks ({time.time()-t0:.1f}s)")

    if not chunks:
        print("[ERROR] No chunks generated. Check your data.")
        sys.exit(1)

    # Step 3: Embed chunks
    print(f"\n[INFO] Embedding {len(chunks)} chunks with {EMBEDDING_MODEL}...")
    t0 = time.time()
    texts = [c.text for c in chunks]
    embeddings = embed_texts(texts, batch_size=128, show_progress=True)
    print(f"   Embedded {len(texts)} chunks -> shape {embeddings.shape} ({time.time()-t0:.1f}s)")

    # Step 4: Build FAISS index
    print("\n[INFO] Building FAISS index...")
    t0 = time.time()
    build_index(chunks, embeddings)
    print(f"   Index built and saved ({time.time()-t0:.1f}s)")

    print(f"\n[SUCCESS] Done! Index saved to: {FAISS_INDEX_PATH}")
    print("\nNext step: uvicorn app.main:app --reload --port 8000")
