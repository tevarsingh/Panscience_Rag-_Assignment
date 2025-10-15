# tests/test_document_service.py
import pytest
from app.services.document_service import chunk_text


def test_chunk_text_basic():
    text = "".join(["abcdefghij" for _ in range(200)])  # 2000 chars
    chunks = chunk_text(text, chunk_size=500, overlap=50)
    assert all(len(c) <= 500 for c in chunks)
    # ensure overlap behavior (there should be multiple chunks)
    assert len(chunks) > 1


def test_chunk_size_greater_than_overlap():
    with pytest.raises(ValueError):
        chunk_text("hello world", chunk_size=10, overlap=10)
```
