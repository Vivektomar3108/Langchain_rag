from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import shutil
from pathlib import Path

from app.database.db import create_tables
from app.models.schemas import (
    ChatRequest, 
    ChatResponse, 
    UploadResponse, 
    ListDocsResponse, 
    DeleteDocResponse,
    DocumentInfo
)
from app.services.chat_service import chat_service
from app.services.document_service import (
    load_documents, 
    split_documents, 
    get_uploaded_documents,
    delete_document
)
from app.services.vector_service import vector_store_service
from app.config.settings import UPLOADED_DOCS_PATH

app = FastAPI(
    title="RAG Chatbot API",
    description="A production-ready RAG chatbot with document upload and chat functionality",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    create_tables()


@app.get("/")
async def root():
    return {
        "message": "Welcome to RAG Chatbot API",
        "endpoints": {
            "chat": "/api/v1/chat",
            "upload_documents": "/api/v1/upload-docs",
            "list_documents": "/api/v1/list-docs",
            "delete_document": "/api/v1/delete-docs/{filename}"
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        answer = chat_service.chat(request.session_id, request.question)
        
        return ChatResponse(
            session_id=request.session_id,
            question=request.question,
            answer=answer
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/upload-docs", response_model=UploadResponse)
async def upload_docs_endpoint(files: List[UploadFile] = File(...)):
    try:
        uploaded_files = []
        
        for file in files:
            if not (file.filename.endswith('.pdf') or file.filename.endswith('.docx')):
                continue
            
            file_path = Path(UPLOADED_DOCS_PATH) / file.filename
            
            with file_path.open("wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            uploaded_files.append(file.filename)
        
        if not uploaded_files:
            raise HTTPException(
                status_code=400, 
                detail="No valid PDF or DOCX files were uploaded"
            )
        
        documents = load_documents(str(UPLOADED_DOCS_PATH))
        chunks = split_documents(documents)
        
        vector_store_service.create_vectorstore(chunks)
        chat_service._build_rag_chain()
        
        return UploadResponse(
            message="Documents uploaded and processed successfully",
            files_uploaded=uploaded_files,
            total_chunks=len(chunks)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/list-docs", response_model=ListDocsResponse)
async def list_docs_endpoint():
    try:
        documents = get_uploaded_documents()
        
        doc_infos = [
            DocumentInfo(filename=doc["filename"], size_bytes=doc["size_bytes"])
            for doc in documents
        ]
        
        return ListDocsResponse(
            documents=doc_infos,
            total_count=len(doc_infos)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/v1/delete-docs/{filename}", response_model=DeleteDocResponse)
async def delete_docs_endpoint(filename: str):
    try:
        success = delete_document(filename)
        
        if not success:
            raise HTTPException(status_code=404, detail=f"File '{filename}' not found")
        
        documents = load_documents(str(UPLOADED_DOCS_PATH))
        
        if documents:
            chunks = split_documents(documents)
            vector_store_service.create_vectorstore(chunks)
            chat_service._build_rag_chain()
        else:
            vector_store_service.delete_vectorstore()
            chat_service._build_rag_chain()
        
        return DeleteDocResponse(
            message=f"Document '{filename}' deleted successfully",
            deleted_file=filename
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
