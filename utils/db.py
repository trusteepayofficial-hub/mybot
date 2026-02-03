import sqlite3
import os

os.makedirs("database", exist_ok=True)

DB_PATH = "database/messages.db"

conn = sqlite3.connect(DB_PATH, check_same_thread=False)
cursor = conn.cursor()

# Users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE,
    username TEXT,
    first_name TEXT,
    last_name TEXT,
    language_code TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

# Chat table
cursor.execute("""
CREATE TABLE IF NOT EXISTS chats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    sender TEXT,
    message TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()


def save_user_info(user_id, username, first_name, last_name, language_code):
    cursor.execute("""
        INSERT OR IGNORE INTO users (user_id, username, first_name, last_name, language_code)
        VALUES (?, ?, ?, ?, ?)
    """, (user_id, username, first_name, last_name, language_code))
    conn.commit()


def save_message(user_id, sender, message):
    cursor.execute("""
        INSERT INTO chats (user_id, sender, message)
        VALUES (?, ?, ?)
    """, (user_id, sender, message))
    conn.commit()


def get_chat_history(user_id):
    cursor.execute("SELECT sender, message, timestamp FROM chats WHERE user_id=? ORDER BY id ASC", (user_id,))
    return cursor.fetchall()
