# app/services/query_service.py
from app.database.store import ChromaStore, MetadataStore
from app.core.config import settings
import os
import requests

chroma_store = ChromaStore()
metadata_store = MetadataStore()


def compute_embedding(text: str) -> List[float]:
    """Compute embedding for text. Tries OpenAI embeddings (if key provided), else raises.
    """
    if settings.OPENAI_API_KEY:
        headers = {"Authorization": f"Bearer {settings.OPENAI_API_KEY}"}
        url = "https://api.openai.com/v1/embeddings"
        payload = {"input": text, "model": "text-embedding-3-small"}
        r = requests.post(url, json=payload, headers=headers, timeout=30)
        r.raise_for_status()
        return r.json()["data"][0]["embedding"]
    else:
        # Fallback: simple hashing to vector — crude fallback for demos
        import hashlib
        import struct
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        # convert digest to list of floats
        vec = [float(b) / 255.0 for b in digest]
        return vec


def call_llm(system_prompt: str, user_prompt: str) -> str:
    """Call external LLM API via REST. Expects LLM_API_URL and LLM_API_KEY in env.
    This is intentionally generic so users can plug OpenAI, Gemini, or any REST model.
    For OpenAI chat completions: LLM_API_URL should be https://api.openai.com/v1/chat/completions
    and LLM_API_KEY set to the OpenAI key.
    """
    api_url = settings.LLM_API_URL
    api_key = settings.LLM_API_KEY
    if not api_key:
        raise RuntimeError("LLM_API_KEY not set in environment")

    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    # We'll attempt to use OpenAI-compatible chat format
    payload = {
        "model": settings.LLM_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "max_tokens": 512,
        "temperature": 0.0,
    }
    r = requests.post(api_url, json=payload, headers=headers, timeout=60)
    r.raise_for_status()
    data = r.json()
    # OpenAI returns choices[0].message.content
    if "choices" in data and len(data["choices"]) > 0:
        return data["choices"][0]["message"]["content"]
    # Fallback: try other common shape
    return data.get("text", "")


def answer_query(query: str, document_ids: list, top_k: int = 4) -> dict:
    # For simplicity, search each document collection and aggregate top hits
    retrieved_chunks = []
    for doc_id in document_ids:
        collection_name = f"doc_{doc_id}"
        q_embedding = compute_embedding(query)
        try:
            res = chroma_store.query(collection_name, q_embedding, n_results=top_k)
            # res contains 'documents', 'metadatas', 'distances'
            docs = res.get("documents", [])
            metadatas = res.get("metadatas", [])
            distances = res.get("distances", [])
            # chroma returns lists within lists because of batched query
            if docs:
                for doc_text, meta, dist in zip(docs[0], metadatas[0], distances[0]):
                    retrieved_chunks.append({"text": doc_text, "meta": meta, "distance": dist})
        except Exception:
            # ignore missing collections or errors for particular docs
            continue

    # Build context from top N retrieved across all documents
    retrieved_chunks = sorted(retrieved_chunks, key=lambda x: x.get("distance", 0))[: top_k * len(document_ids)]
    context_text = "\n\n---\n\n".join([c["text"] for c in retrieved_chunks])

    system_prompt = "You are an assistant that answers questions based on provided document context. Use only the context when answering and be concise."
    user_prompt = f"Context:\n{context_text}\n\nUser question: {query}\n\nGive a concise answer and list source chunk metadata."

    answer = call_llm(system_prompt, user_prompt)

    return {"answer": answer, "sources": retrieved_chunks}
```
