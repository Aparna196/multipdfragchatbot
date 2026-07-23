"""Central configuration for the retrieval pipeline."""

from dataclasses import dataclass


@dataclass(frozen=True)
class RetrievalConfig:
    chunk_size: int = 1_000
    chunk_overlap: int = 150
    top_k: int = 4
    collection_name: str = "uploaded_pdfs"
