from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from app.config.settings import GOOGLE_API_KEY, GEMINI_MODEL
from app.services.vector_service import vector_store_service
from app.database.db import get_chat_history, insert_chat_log


class ChatService:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model=GEMINI_MODEL,
            google_api_key=GOOGLE_API_KEY,
        )
        self.output_parser = StrOutputParser()
        self._build_rag_chain()
    
    def _build_rag_chain(self):
        contextualize_prompt = ChatPromptTemplate.from_messages([
            ("system", """Given a chat history and the latest user question
which might reference context in the chat history,
formulate a standalone question which can be understood
without the chat history.
Do NOT answer the question, just reformulate it if needed
and otherwise return it as is."""),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ])
        
        answer_prompt = ChatPromptTemplate.from_template("""Answer the question based on the context below.

Context:
{context}

Question:
{question}

Instructions:
- If the context contains relevant information, use it to answer the question.
- If the context does NOT contain relevant information, clearly state "The answer is not found in the uploaded documents." and then provide a general answer based on your knowledge.
- Be clear about whether you're answering from the documents or from general knowledge.

Answer:""")
        
        docs_to_string = RunnableLambda(
            lambda docs: "\n\n".join(doc.page_content for doc in docs) if docs else "No relevant context found."
        )
        
        contextualize_chain = (
            contextualize_prompt
            | self.llm
            | self.output_parser
        )
        
        retriever = vector_store_service.get_retriever()
        
        if retriever is None:
            self.rag_chain = None
            return
        
        history_aware_retrieval = contextualize_chain | retriever
        
        self.rag_chain = (
            {
                "context": history_aware_retrieval | docs_to_string,
                "question": RunnablePassthrough()
            }
            | answer_prompt
            | self.llm
            | self.output_parser
        )
    
    def chat(self, session_id: str, question: str) -> str:
        chat_history = get_chat_history(session_id)
        
        # Always rebuild the chain to ensure we have the latest vector store
        if self.rag_chain is None:
            self._build_rag_chain()
        
        if self.rag_chain is not None:
            answer = self.rag_chain.invoke({
                "input": question,
                "chat_history": chat_history
            })
        else:
            prompt = ChatPromptTemplate.from_messages([
                ("system", "You are a helpful AI assistant. Answer questions based on your knowledge."),
                MessagesPlaceholder("chat_history"),
                ("human", "{input}"),
            ])
            chain = prompt | self.llm | self.output_parser
            answer = chain.invoke({
                "input": question,
                "chat_history": chat_history
            })
        
        insert_chat_log(session_id, question, answer)
        
        return answer


chat_service = ChatService()
