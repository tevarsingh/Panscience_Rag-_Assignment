# app/database/store.py
import sqlite3
import uuid
import time
from typing import List, Dict, Any
import os
import chromadb
from chromadb.config import Settings as ChromaSettings
from chromadb.utils import embedding_functions
from app.core.config import settings


class MetadataStore:
    def __init__(self, db_path: str | None = None):
        self.db_path = db_path or settings.DATABASE_PATH
        self._ensure_db()

    def _ensure_db(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                filename TEXT,
                upload_ts INTEGER,
                status TEXT
            )
            """
        )
        conn.commit()
        conn.close()

    def create_document(self, filename: str, status: str = "processing") -> str:
        doc_id = str(uuid.uuid4())
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute(
            "INSERT INTO documents (id, filename, upload_ts, status) VALUES (?, ?, ?, ?)",
            (doc_id, filename, int(time.time()), status),
        )
        conn.commit()
        conn.close()
        return doc_id

    def update_status(self, doc_id: str, status: str):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("UPDATE documents SET status = ? WHERE id = ?", (status, doc_id))
        conn.commit()
        conn.close()

    def list_documents(self) -> List[Dict[str, Any]]:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT id, filename, upload_ts, status FROM documents")
        rows = c.fetchall()
        conn.close()
        return [
            {"id": r[0], "filename": r[1], "upload_ts": r[2], "status": r[3]} for r in rows
        ]


class ChromaStore:
    def __init__(self, persist_directory: str = None):
        # Use HTTP client to connect to a running Chroma server (container in docker-compose)
        # settings.CHROMA_HOST expected like http://chroma:8000
        host = os.getenv("CHROMA_HOST", "http://chroma:8000")
        port = int(os.getenv("CHROMA_API_PORT", 8000))
        url = host
        # chromadb.HttpClient expects host and port separately sometimes; use Client with Settings
        self.client = chromadb.HttpClient(host=url)

    def create_collection(self, name: str):
        try:
            return self.client.create_collection(name=name)
        except Exception:
            return self.client.get_collection(name=name)

    def add_documents(self, collection_name: str, documents: List[str], metadatas: List[dict], ids: List[str]):
        col = self.create_collection(collection_name)
        col.add(documents=documents, metadatas=metadatas, ids=ids)

    def query(self, collection_name: str, query_embedding, n_results: int = 4):
        col = self.create_collection(collection_name)
        results = col.query(query_embeddings=[query_embedding], n_results=n_results, include=['metadatas', 'documents', 'distances'])
        return results



























