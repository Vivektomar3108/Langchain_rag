from pydantic import BaseModel
from typing import Optional


class ChatRequest(BaseModel):
    session_id: str
    question: str


class ChatResponse(BaseModel):
    session_id: str
    question: str
    answer: str


class UploadResponse(BaseModel):
    message: str
    files_uploaded: list[str]
    total_chunks: int


class DocumentInfo(BaseModel):
    filename: str
    size_bytes: int


class ListDocsResponse(BaseModel):
    documents: list[DocumentInfo]
    total_count: int


class DeleteDocResponse(BaseModel):
    message: str
    deleted_file: str
