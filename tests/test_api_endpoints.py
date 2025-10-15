# tests/test_api_endpoints.py
from fastapi.testclient import TestClient
from app.main import app
import json

client = TestClient(app)


def test_list_documents_empty():
    r = client.get("/documents")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_query_missing_payload():
    r = client.post("/query", json={})
    assert r.status_code == 400
```

---