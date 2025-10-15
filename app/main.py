# app/main.py
from fastapi import FastAPI, UploadFile, File, HTTPException
from typing import List
from app.services.document_service import process_uploaded_pdf
from app.services.query_service import answer_query
from app.database.store import MetadataStore
from app.core.config import settings
import uvicorn

app = FastAPI(title=settings.APP_NAME)
metadata_store = MetadataStore()


@app.post("/documents/upload")
async def upload_documents(files: List[UploadFile] = File(...)):
    if len(files) > settings.MAX_UPLOAD_DOCS:
        raise HTTPException(status_code=400, detail=f"Max {settings.MAX_UPLOAD_DOCS} files allowed")

    responses = []
    for f in files:
        content = await f.read()
        # process synchronously for simplicity; production could enqueue
        result = process_uploaded_pdf(f.filename, content)
        responses.append(result)

    return {"status": "processing_complete", "documents": responses}


@app.post("/query")
def query(payload: dict):
    query_text = payload.get("query")
    document_ids = payload.get("document_ids", [])
    if not query_text or not isinstance(document_ids, list) or not document_ids:
        raise HTTPException(status_code=400, detail="Provide 'query' and list of 'document_ids'")

    result = answer_query(query_text, document_ids)
    return result


@app.get("/documents")
def list_documents():
    return metadata_store.list_documents()


if __name__ == "__main__":
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=True)
```