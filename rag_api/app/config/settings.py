import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent.parent

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "models/text-embedding-004")

VECTOR_DB_PATH = BASE_DIR / os.getenv("VECTOR_DB_PATH", "chroma_db")
UPLOADED_DOCS_PATH = BASE_DIR / os.getenv("UPLOADED_DOCS_PATH", "uploaded_docs")
SQLITE_DB_NAME = BASE_DIR / os.getenv("SQLITE_DB_NAME", "rag_app.db")

CHUNK_SIZE = 500
CHUNK_OVERLAP = 100
RETRIEVER_K = 2

VECTOR_DB_PATH.mkdir(exist_ok=True)
UPLOADED_DOCS_PATH.mkdir(exist_ok=True)
