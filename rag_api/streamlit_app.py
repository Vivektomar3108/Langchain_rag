import streamlit as st
import requests
import uuid
from pathlib import Path

API_BASE_URL = "http://localhost:8000/api/v1"


def initialize_session():
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    if "messages" not in st.session_state:
        st.session_state.messages = []


def upload_documents(files):
    files_data = [("files", (file.name, file, file.type)) for file in files]
    response = requests.post(f"{API_BASE_URL}/upload-docs", files=files_data)
    return response.json()


def get_documents():
    response = requests.get(f"{API_BASE_URL}/list-docs")
    return response.json()


def delete_document(filename):
    response = requests.delete(f"{API_BASE_URL}/delete-docs/{filename}")
    return response.json()


def send_message(question):
    response = requests.post(
        f"{API_BASE_URL}/chat",
        json={"session_id": st.session_state.session_id, "question": question}
    )
    return response.json()


def main():
    st.set_page_config(page_title="RAG Chatbot", page_icon="🤖", layout="wide")
    
    initialize_session()
    
    st.title("🤖 RAG Chatbot")
    st.markdown("Upload documents and ask questions!")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("💬 Chat")
        
        chat_container = st.container(height=400)
        with chat_container:
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.write(message["content"])
        
        user_input = st.chat_input("Type your question here...")
        
        if user_input:
            st.session_state.messages.append({"role": "user", "content": user_input})
            
            with chat_container:
                with st.chat_message("user"):
                    st.write(user_input)
            
            with st.spinner("Thinking..."):
                response = send_message(user_input)
                bot_response = response["answer"]
            
            st.session_state.messages.append({"role": "assistant", "content": bot_response})
            
            with chat_container:
                with st.chat_message("assistant"):
                    st.write(bot_response)
            
            st.rerun()
        
        if st.button("🗑️ Clear Chat History"):
            st.session_state.messages = []
            st.session_state.session_id = str(uuid.uuid4())
            st.rerun()
    
    with col2:
        st.subheader("📁 Document Management")
        
        uploaded_files = st.file_uploader(
            "Upload PDF or DOCX files",
            type=["pdf", "docx"],
            accept_multiple_files=True
        )
        
        if st.button("📤 Upload Documents") and uploaded_files:
            with st.spinner("Uploading and processing documents..."):
                result = upload_documents(uploaded_files)
                st.success(f"✅ {result['message']}")
                st.info(f"Files uploaded: {len(result['files_uploaded'])}")
                st.info(f"Total chunks created: {result['total_chunks']}")
        
        st.divider()
        
        st.subheader("📚 Uploaded Documents")
        
        try:
            docs_data = get_documents()
            documents = docs_data["documents"]
            
            if documents:
                for doc in documents:
                    col_a, col_b = st.columns([3, 1])
                    with col_a:
                        st.text(f"📄 {doc['filename']}")
                        st.caption(f"{doc['size_bytes'] / 1024:.1f} KB")
                    with col_b:
                        if st.button("🗑️", key=doc['filename']):
                            with st.spinner(f"Deleting {doc['filename']}..."):
                                delete_document(doc['filename'])
                                st.success(f"Deleted {doc['filename']}")
                                st.rerun()
            else:
                st.info("No documents uploaded yet")
        except Exception as e:
            st.error(f"Error loading documents: {e}")


if __name__ == "__main__":
    main()
