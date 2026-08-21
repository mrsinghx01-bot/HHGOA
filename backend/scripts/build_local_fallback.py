"""
Generate the tiny fallback dataset index locally and save it.
This index will be committed to git so the web server doesn't need to rebuild it at runtime.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.rag.loader import _generate_fallback_dataset
from app.rag.chunker import chunk_documents
from app.rag.embeddings import embed_texts
from app.rag.vector_store import build_index

if __name__ == "__main__":
    print("Generating local fallback dataset...")
    docs = _generate_fallback_dataset(50)
    print(f"Generated {len(docs)} documents.")
    
    print("Chunking documents...")
    chunks = chunk_documents(docs)
    print(f"Generated {len(chunks)} chunks.")
    
    print("Generating embeddings...")
    texts = [c.text for c in chunks]
    embeddings = embed_texts(texts, batch_size=32, show_progress=True)
    
    print("Building and saving index...")
    build_index(chunks, embeddings)
    print("Index saved successfully to backend/data/index/!")
