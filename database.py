import sqlite3
import hashlib
from datetime import datetime

DB_NAME = "app_users.db"


def init_db():
    """Creates users and search_history tables if they do not exist."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS search_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            prompt TEXT NOT NULL,
            status TEXT NOT NULL,
            iterations INTEGER NOT NULL,
            final_code TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def register_user(full_name: str, email: str, password: str):
    """Registers a new user account."""
    init_db()
    email = email.strip().lower()
    if not full_name.strip() or not email or not password:
        return False, "Please fill in all fields."
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (full_name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
            (full_name.strip(), email, _hash_password(password), datetime.now().strftime("%Y-%m-%d %H:%M"))
        )
        conn.commit()
        return True, "Account created successfully! Please Sign In."
    except sqlite3.IntegrityError:
        return False, "An account with this email already exists. Please Sign In."
    finally:
        conn.close()


def authenticate_user(email: str, password: str):
    """Verifies user credentials for Sign In."""
    init_db()
    email = email.strip().lower()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT full_name, email FROM users WHERE email = ? AND password_hash = ?",
        (email, _hash_password(password))
    )
    row = cursor.fetchone()
    conn.close()
    if row:
        return True, {"name": row[0], "email": row[1]}
    return False, "Invalid email or password."


def save_user_history(user_email: str, prompt: str, status: str, iterations: int, final_code: str):
    """Saves a prompt run into the logged-in user's history."""
    init_db()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO search_history (user_email, prompt, status, iterations, final_code, timestamp)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            user_email.lower(),
            prompt,
            status,
            iterations,
            final_code,
            datetime.now().strftime("%d %b %Y, %I:%M %p")
        )
    )
    conn.commit()
    conn.close()


def get_user_history(user_email: str):
    """Fetches all past prompts and generated code for a specific user."""
    init_db()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT prompt, status, iterations, final_code, timestamp
        FROM search_history
        WHERE user_email = ?
        ORDER BY id DESC
        """,
        (user_email.lower(),)
    )
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            "prompt": r[0],
            "status": r[1],
            "iterations": r[2],
            "code": r[3],
            "timestamp": r[4]
        }
        for r in rows
    ]


def clear_user_history(user_email: str):
    """Deletes search history for the current user."""
    init_db()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM search_history WHERE user_email = ?", (user_email.lower(),))
    conn.commit()
    conn.close()
