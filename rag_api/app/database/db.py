import sqlite3
from langchain_core.messages import HumanMessage, AIMessage
from app.config.settings import SQLITE_DB_NAME


def get_db_connection():
    conn = sqlite3.connect(str(SQLITE_DB_NAME))
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS application_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            user_query TEXT NOT NULL,
            gpt_response TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()


def insert_chat_log(session_id: str, user_query: str, gpt_response: str):
    conn = get_db_connection()
    conn.execute(
        'INSERT INTO application_logs (session_id, user_query, gpt_response) VALUES (?, ?, ?)',
        (session_id, user_query, gpt_response)
    )
    conn.commit()
    conn.close()


def get_chat_history(session_id: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        'SELECT user_query, gpt_response FROM application_logs WHERE session_id = ? ORDER BY created_at',
        (session_id,)
    )
    
    rows = cursor.fetchall()
    
    if len(rows) > 30:
        rows = rows[20:]
    
    messages = []
    for row in rows:
        messages.extend([
            HumanMessage(content=row["user_query"]),
            AIMessage(content=row["gpt_response"])
        ])
    
    conn.close()
    return messages
