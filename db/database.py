# db/database.py
# This file handles the database connection and setup

import sqlite3
import os

#path where our database file will be saved
DB_PATH = os.path.join("data","documents.db")



'''os.path.join("data","documents.db") → This constructs a file path in a cross‑platform way.

"data" is the folder name.

"documents.db" is the database file name.

On Windows, this becomes data\documents.db.

On Linux/macOS, it becomes data/documents.db.

DB_PATH → This variable now holds the full path string. You can use it later when connecting to SQLite.'''

def get_connection():
    """Create and return database connection"""
    return sqlite3.connect(DB_PATH)

def init_db():
    """Create tables if they don't exist"""
    conn = get_connection()
    cursor = conn.cursor()

    # Table to store documents

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            path TEXT,
            thumbnail_path TEXT,
            tags TEXT,
            description TEXT,
            upload_date TEXT,
            lecture_date TEXT,
            total_pages INTEGER
        )
    """)

    # Table to track which pages user has read
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS page_visits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER,
            page_number INTEGER,
            timestamp TEXT
        )
    """)

    # Table to track app usage (clicks, etc.)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS app_visits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT,
            timestamp TEXT
        )
    """)


    conn.commit()
    conn.close()
    print("Database initialized successfully!")