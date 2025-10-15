# app/services/document_service.py
import io
from typing import List, Tuple
from app.database.store import MetadataStore, ChromaStore
from app.core.config import settings
import PyPDF2
import os
import uuid

metadata_store = MetadataStore()
chroma_store = ChromaStore()


def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
    texts = []
    for page in reader.pages:
        try:
            texts.append(page.extract_text() or "")
        except Exception:
            texts.append("")
    return "\n".join(texts)


def chunk_text(text: str, chunk_size: int = None, overlap: int = None) -> List[str]:
    chunk_size = chunk_size or settings.CHUNK_SIZE
    overlap = overlap or settings.CHUNK_OVERLAP
    if chunk_size <= overlap:
        raise ValueError("chunk_size must be larger than overlap")
    chunks = []
    start = 0
    text_len = len(text)
    while start < text_len:
        end = min(start + chunk_size, text_len)
        chunk = text[start:end]
        chunks.append(chunk.strip())
        start = end - overlap
        if start < 0:
            start = 0
    return [c for c in chunks if c]


def process_uploaded_pdf(filename: str, file_bytes: bytes) -> dict:
    # Create metadata record
    doc_id = metadata_store.create_document(filename)
    try:
        raw_text = extract_text_from_pdf(file_bytes)
        chunks = chunk_text(raw_text)

        # Store chunks in Chroma with ids that tie back to doc_id
        collection_name = f"doc_{doc_id}"
        doc_chunk_ids = []
        docs_for_store = []
        metas = []
        for idx, chunk in enumerate(chunks):
            chunk_id = f"{doc_id}::chunk::{idx}"
            doc_chunk_ids.append(chunk_id)
            docs_for_store.append(chunk)
            metas.append({"doc_id": doc_id, "chunk_index": idx, "source_filename": filename})

        if docs_for_store:
            chroma_store.add_documents(collection_name, documents=docs_for_store, metadatas=metas, ids=doc_chunk_ids)

        metadata_store.update_status(doc_id, "processed")
        return {"doc_id": doc_id, "chunks": len(docs_for_store)}
    except Exception as e:
        metadata_store.update_status(doc_id, "failed")
        raise e
```
