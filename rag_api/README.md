# RAG Chatbot API

A production-ready Retrieval-Augmented Generation (RAG) chatbot API built with FastAPI and LangChain, designed for educational purposes.

## Features

- **User-Friendly Streamlit Interface**: Clean, intuitive chat interface for students
- **Document Upload**: Upload PDF and DOCX files for the chatbot to reference
- **Smart Chat Interface**: 
  - Works as a normal chatbot when no documents are uploaded
  - Uses RAG when documents are available
  - Falls back to general knowledge when answer not found in documents
- **Transparent Responses**: Bot clearly indicates if answering from documents or general knowledge
- **Document Management**: List and delete uploaded documents with one click
- **Vector Store**: Uses ChromaDB for efficient document retrieval
- **Chat History**: SQLite database stores conversation history per session

## Project Structure

```
rag_api/
├── app/
│   ├── api/
│   │   └── routes.py          # API endpoint definitions
│   ├── config/
│   │   └── settings.py        # Configuration and environment variables
│   ├── database/
│   │   └── db.py              # SQLite database operations
│   ├── models/
│   │   └── schemas.py         # Pydantic models for request/response
│   ├── services/
│   │   ├── chat_service.py    # RAG chain and chat logic
│   │   ├── document_service.py # Document loading and processing
│   │   └── vector_service.py  # Vector store operations
│   └── main.py                # FastAPI application entry point
├── streamlit_app.py           # Streamlit web interface
├── uploaded_docs/             # Storage for uploaded documents
├── chroma_db/                 # Vector database storage
├── .env                       # Environment variables
├── .env.example               # Example environment file
└── requirements.txt           # Python dependencies
```

## Setup Instructions

### 1. Install Dependencies

```bash
cd rag_api
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and add your Google API key:

```bash
cp .env.example .env
```

Edit `.env` and replace `your_google_api_key_here` with your actual Google API key.

### 3. Run the Server

**Terminal 1 - Start the API Server:**
```bash
cd rag_api
source ../venv/bin/activate  # or your virtual environment path
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Start the Streamlit Interface:**
```bash
cd rag_api
source ../venv/bin/activate  # or your virtual environment path
streamlit run streamlit_app.py
```

The API will be available at `http://localhost:8000`  
The Streamlit UI will be available at `http://localhost:8501`

## API Endpoints

### 1. Upload Documents
**POST** `/api/v1/upload-docs`

Upload PDF or DOCX files to the knowledge base.

```bash
curl -X POST "http://localhost:8000/api/v1/upload-docs" \
  -F "files=@document1.pdf" \
  -F "files=@document2.docx"
```

### 2. Chat
**POST** `/api/v1/chat`

Ask questions based on uploaded documents.

```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "user-123",
    "question": "What is the financial performance in 2024?"
  }'
```

### 3. List Documents
**GET** `/api/v1/list-docs`

List all uploaded documents.

```bash
curl -X GET "http://localhost:8000/api/v1/list-docs"
```

### 4. Delete Document
**DELETE** `/api/v1/delete-docs/{filename}`

Delete a specific document.

```bash
curl -X DELETE "http://localhost:8000/api/v1/delete-docs/document1.pdf"
```

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## How It Works

### Document Upload Flow
1. Files are uploaded and saved to `uploaded_docs/`
2. Documents are loaded using PyPDFLoader or Docx2txtLoader
3. Text is split into chunks (500 chars with 100 char overlap)
4. Chunks are embedded using Google's embedding model
5. Embeddings are stored in ChromaDB vector database

### Chat Flow

**Without Documents:**
1. User sends a question with a session_id
2. Previous chat history is retrieved from SQLite
3. Bot uses normal LLM chain to answer based on general knowledge
4. Question and answer are saved to chat history

**With Documents:**
1. User sends a question with a session_id
2. Previous chat history is retrieved from SQLite
3. Question is contextualized based on chat history
4. Relevant document chunks are retrieved from vector store
5. LLM generates an answer:
   - If context contains relevant info → answers from documents
   - If context doesn't contain info → states "answer not found in documents" and provides general knowledge answer
6. Question and answer are saved to chat history

## Key Components

### Services

- **document_service.py**: Handles document loading, chunking, and file management
- **vector_service.py**: Manages ChromaDB vector store operations
- **chat_service.py**: Implements RAG chain with history-aware retrieval

### Database

- **db.py**: SQLite operations for storing chat history
- Automatically limits history to last 30 exchanges to avoid context window issues

### Configuration

- **settings.py**: Centralized configuration using environment variables
- Configurable chunk size, overlap, and retrieval parameters

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| GOOGLE_API_KEY | Your Google API key | Required |
| GEMINI_MODEL | Gemini model name | gemini-2.5-flash |
| EMBEDDING_MODEL | Embedding model name | models/text-embedding-004 |
| VECTOR_DB_PATH | Vector database path | ./chroma_db |
| UPLOADED_DOCS_PATH | Uploaded documents path | ./uploaded_docs |
| SQLITE_DB_NAME | SQLite database name | rag_app.db |


## Troubleshooting

**No documents uploaded error**: Upload documents first using `/upload-docs` endpoint

**Import errors**: Ensure all dependencies are installed with `pip install -r requirements.txt`

**API key errors**: Verify your Google API key is correctly set in `.env` file

## License

This project is created for educational purposes.
