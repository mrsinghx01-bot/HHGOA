"""
Download and process MSMARCO-XI dataset from HuggingFace.
Usage: python scripts/download_dataset.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(levelname)s: %(message)s")

from app.rag.loader import load_and_process_dataset
from app.config import DATASET_NAME, DATASET_LIMIT, PROCESSED_FILE

if __name__ == "__main__":
    print("===============================================")
    print("  VoxRAG - Dataset Download & Processing")
    print("===============================================")
    print(f"  Dataset:  {DATASET_NAME}")
    print(f"  Limit:    {DATASET_LIMIT} documents")
    print(f"  Output:   {PROCESSED_FILE}")
    print("===============================================")

    docs = load_and_process_dataset()
    print(f"\n[SUCCESS] Done! Processed {len(docs)} documents.")
    print(f"   Saved to: {PROCESSED_FILE}")
    print(f"\nNext step: python scripts/build_index.py")
