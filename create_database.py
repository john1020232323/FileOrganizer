import sqlite3

database = "categories.db"
create_tables = [
    """CREATE TABLE IF NOT EXISTS categories(
    id INTEGER PRIMARY KEY AUTO INCREMENT,
    name TEXT UNIQUE NOT NULL,
    );""",

    """CREATE TABLE IF NOT EXISTS suffixes(
    id INTEGER PRIMARY KEY AUTO INCREMENT,
    suffix TEXT NOT NULL UNIQUE,
    category_id INTEGER NOT NULL,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
    );"""
]

def create_tables():
    with sqlite3.connect(database) as conn:
        cur = conn.cursor()
        for statement in create_tables:
            cur.execute(statement)
        conn.commit()