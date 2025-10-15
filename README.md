# Panscience_Rag-_Assignment

# RAG Pipeline Project

A full-stack Retrieval-Augmented Generation (RAG) application built with FastAPI, ChromaDB, and a REST-based LLM provider. The system supports uploading PDF documents, chunking and embedding their content, storing embeddings in ChromaDB, and answering user queries using retrieved document chunks.

## Features

- Upload up to 20 PDF documents at once.
- PDF text extraction and chunking with overlap.
- Embeddings stored in ChromaDB (client-server mode).
- Query endpoint that retrieves relevant chunks and calls an external LLM to generate answers.
- Dockerized with `docker-compose` (includes ChromaDB service).
- Unit and basic integration tests with `pytest`.


## Project Structure
See the repository tree for file layout. The `app/` folder contains the FastAPI application and services.

PANSCIENCE_RAG_ASSIGNMNET
/rag-pipeline-project/
├── app/
│   ├── __init__.py
│   ├── main.py             # FastAPI app, endpoints
│   ├── services/
│   │   ├── document_service.py # Logic for PDF processing, chunking, embedding
│   │   └── query_service.py    # Logic for RAG pipeline (retrieval & generation)
│   ├── core/
│   │   └── config.py         # Configuration management (env variables)
│   └── database/
│       ├── __init__.py
│       └── store.py          # Manages vector DB and metadata DB interactions
├── tests/
│   ├── test_document_service.py
│   └── test_api_endpoints.py
├── .env.example              # Example environment variables
├── .gitignore
├── Dockerfile                # Dockerfile for the FastAPI application
├── docker-compose.yml        # Docker Compose setup
├── requirements.txt          # Python dependencies
└── README.md                 # Project documentation



## Requirements
- Docker & Docker Compose
- Python 3.11 (for local development without Docker)