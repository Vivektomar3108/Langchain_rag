from typing import List
from langchain_community.vectorstores import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.documents import Document
from app.config.settings import (
    GOOGLE_API_KEY, 
    EMBEDDING_MODEL, 
    VECTOR_DB_PATH,
    RETRIEVER_K
)


class VectorStoreService:
    def __init__(self):
        self.embedding_model = GoogleGenerativeAIEmbeddings(
            model=EMBEDDING_MODEL,
            google_api_key=GOOGLE_API_KEY
        )
        self.collection_name = "rag_collection"
        self.vectorstore = None
        self._load_vectorstore()
    
    def _load_vectorstore(self):
        try:
            self.vectorstore = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embedding_model,
                persist_directory=str(VECTOR_DB_PATH)
            )
        except:
            self.vectorstore = None
    
    def create_vectorstore(self, chunks: List[Document]):
        # Delete existing vector store first to ensure clean state
        if self.vectorstore is not None:
            try:
                self.vectorstore.delete_collection()
            except:
                pass
        
        self.vectorstore = Chroma.from_documents(
            collection_name=self.collection_name,
            documents=chunks,
            embedding=self.embedding_model,
            persist_directory=str(VECTOR_DB_PATH)
        )
    
    def get_retriever(self):
        if self.vectorstore is None:
            self._load_vectorstore()
        
        if self.vectorstore is None:
            return None
        
        return self.vectorstore.as_retriever(search_kwargs={"k": RETRIEVER_K})
    
    def delete_vectorstore(self):
        if self.vectorstore is not None:
            try:
                self.vectorstore.delete_collection()
            except:
                pass
            self.vectorstore = None
    
    def reload_vectorstore(self):
        """Force reload the vector store from disk"""
        self.vectorstore = None
        self._load_vectorstore()


vector_store_service = VectorStoreService()
