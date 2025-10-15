# app/core/config.py
import os
from pydantic import BaseSettings


class Settings(BaseSettings):
APP_NAME: str = "RAG Pipeline"
HOST: str = "0.0.0.0"
PORT: int = 8000


# Chroma server
CHROMA_HOST: str = os.getenv("CHROMA_HOST", "http://chroma:8000")
CHROMA_API_PORT: int = int(os.getenv("CHROMA_API_PORT", 8000))


# LLM/API
LLM_API_URL: str = os.getenv("LLM_API_URL", "https://api.openai.com/v1/chat/completions")
LLM_API_KEY: str | None = os.getenv("LLM_API_KEY")
LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini")


# Embeddings (OpenAI or local)
OPENAI_API_KEY: str | None = os.getenv("OPENAI_API_KEY")


# Chunking
CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", 1000))
CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", 200))


# Misc
MAX_UPLOAD_DOCS: int = int(os.getenv("MAX_UPLOAD_DOCS", 20))


DATABASE_PATH: str = os.getenv("DATABASE_PATH", "./metadata.db")


class Config:
env_file = ".env"


settings = Settings()