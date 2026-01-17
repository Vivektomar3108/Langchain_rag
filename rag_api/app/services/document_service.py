import os
from pathlib import Path
from typing import List
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from app.config.settings import UPLOADED_DOCS_PATH, CHUNK_SIZE, CHUNK_OVERLAP


def load_documents(folder_path: str) -> List[Document]:
    documents = []
    
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        
        if filename.endswith('.pdf'):
            loader = PyPDFLoader(file_path)
        elif filename.endswith('.docx'):
            loader = Docx2txtLoader(file_path)
        else:
            continue
            
        documents.extend(loader.load())
    
    return documents


def split_documents(documents: List[Document]) -> List[Document]:
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    
    chunks = text_splitter.split_documents(documents)
    return chunks


def get_uploaded_documents():
    docs_path = Path(UPLOADED_DOCS_PATH)
    documents = []
    
    for file_path in docs_path.iterdir():
        if file_path.is_file() and file_path.suffix in ['.pdf', '.docx']:
            documents.append({
                "filename": file_path.name,
                "size_bytes": file_path.stat().st_size
            })
    
    return documents


def delete_document(filename: str) -> bool:
    file_path = Path(UPLOADED_DOCS_PATH) / filename
    
    if file_path.exists() and file_path.is_file():
        file_path.unlink()
        return True
    
    return False
