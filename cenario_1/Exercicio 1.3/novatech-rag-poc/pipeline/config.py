"""Shared constants for the NovaTech RAG pipeline."""
from pathlib import Path

DOCS_DIR = Path(__file__).parent.parent / "docs"
CHROMA_DIR = Path(__file__).parent / "chroma_db"
COLLECTION_NAME = "novatech_docs"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
OVERLAP_TOKENS = 50

# PROC-042 versioning — update when a newer version is indexed
PROC_042_LATEST_VERSION = "v2"
PROC_042_V1_FONTE = "PROC-042-frete-especial-v1"
