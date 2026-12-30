import sqlite3
from pathlib import Path

from pathlib import Path
import sys

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent

database = BASE_DIR / "categories.db"

create_table = [
    """CREATE TABLE IF NOT EXISTS categories(
    id INTEGER PRIMARY KEY,
    name TEXT UNIQUE NOT NULL
    );""",

    """CREATE TABLE IF NOT EXISTS suffixes(
    id INTEGER PRIMARY KEY,
    suffix TEXT NOT NULL UNIQUE,
    category_id INTEGER NOT NULL,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
    );"""
]

def create_tables():
    with sqlite3.connect(database) as conn:
        cur = conn.cursor()
        for statement in create_table:
            cur.execute(statement)
        conn.commit()