import sqlite3
from datetime import datetime
from config import DB_PATH

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db_connection() as conn:
        # Table for videos metadata
        conn.execute("""
            CREATE TABLE IF NOT EXISTS videos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT UNIQUE,
                original_name TEXT,
                size INTEGER,
                uploader TEXT,
                uploaded_at TEXT
            )
        """)
        # Table for chat messages
        conn.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user TEXT,
                message TEXT,
                timestamp TEXT
            )
        """)
        # Table for logs
        conn.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event TEXT,
                detail TEXT,
                timestamp TEXT
            )
        """)
        conn.commit()

# Helper functions
def add_video(filename, original_name, size, uploader):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_db_connection() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO videos (filename, original_name, size, uploader, uploaded_at) VALUES (?, ?, ?, ?, ?)",
            (filename, original_name, size, uploader, timestamp)
        )
        conn.commit()

def get_all_videos():
    with get_db_connection() as conn:
        cursor = conn.execute("SELECT filename, original_name, size, uploader, uploaded_at FROM videos ORDER BY uploaded_at DESC")
        return [dict(row) for row in cursor.fetchall()]

def get_video_by_filename(filename):
    with get_db_connection() as conn:
        cursor = conn.execute("SELECT * FROM videos WHERE filename = ?", (filename,))
        row = cursor.fetchone()
        return dict(row) if row else None

def add_chat_message(user, message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    time_only = datetime.now().strftime("%H:%M")
    with get_db_connection() as conn:
        conn.execute(
            "INSERT INTO chat_messages (user, message, timestamp) VALUES (?, ?, ?)",
            (user, message, timestamp)
        )
        conn.commit()
    return {"user": user, "message": message, "time": time_only}

def get_recent_chat_messages(limit=50):
    with get_db_connection() as conn:
        # Order by id desc to get recent, then reverse in Python to show chronological order
        cursor = conn.execute(
            "SELECT user, message, timestamp FROM chat_messages ORDER BY id DESC LIMIT ?", (limit,)
        )
        rows = cursor.fetchall()
        messages = []
        for row in reversed(rows):
            # Parse timestamp to extract H:M for frontend display consistency
            try:
                dt = datetime.strptime(row["timestamp"], "%Y-%m-%d %H:%M:%S")
                time_only = dt.strftime("%H:%M")
            except Exception:
                time_only = datetime.now().strftime("%H:%M")
            messages.append({
                "user": row["user"],
                "message": row["message"],
                "time": time_only
            })
        return messages

def add_log(event, detail):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_db_connection() as conn:
        conn.execute(
            "INSERT INTO logs (event, detail, timestamp) VALUES (?, ?, ?)",
            (event, detail, timestamp)
        )
        conn.commit()
