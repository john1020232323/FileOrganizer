import re
import sqlite3
import csv

from pathlib import Path
from typing import Callable

BASE_DIR = Path(__file__).resolve().parent
database = BASE_DIR / "categories.db"


def load(conn : sqlite3.Connection) -> dict[str, str]:
    previous_factory = conn.row_factory
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
        """
        SELECT s.suffix, c.name AS category
        FROM suffixes as s
        JOIN categories as c
            ON s.category_id = c.id;
        """
        ).fetchall()
    finally:
        conn.row_factory = previous_factory
    return {row["suffix"] : row["category"] for row in rows}


def display(
    categories : dict[str, str], 
    print_fn : Callable[..., None] = print
    ) -> bool:
    if not categories:
        print_fn("\nNo extensions added yet")
        return False
    else:
        print_fn("\nCATEGORIES AND FOLDER:")
        for i, (k, v) in enumerate(categories.items(), 1):
            print_fn(f'{i}. {k} ---> {v}')
    return True
    

def validate_ext(
    ext : str,
    extensions : dict[str,str], 
    print_fn : Callable[..., None] = print,
    ) -> bool:
    if re.findall(r"^(?:[\w-]+\.?)+$", ext):
        print_fn("Must start with a dot")
        return False
    elif not re.findall(r"^(?:\.[\w-]+)+$", ext):
        print_fn("Contains weird characters or combinations")
        return False
    if ext in extensions.keys():
        print_fn(f"{ext} already in the list, delete existing if you want to update")
        return False
    return True


def add(
    categories : dict[str,str],
    input_fn : Callable[[str], object] = input,
    validate_fn : Callable[[str, dict], bool] = validate_ext
    ) -> dict[str, str]:
    extension_pair = {}
    while True:
        ext = input_fn("\nExtension (q to exit): ").strip()
        if ext == "q" or ext == "Q":
            break
        elif validate_fn(ext, categories):
            folder = input("Folder: ").title().strip()
            extension_pair[ext] = folder
        else:
            continue
    return extension_pair
        #Points to save and display


def save(
    to_add : dict[str, str], 
    conn : sqlite3.Connection,
    categories : dict[str, str],
    ) -> int:

    # target = category.lower()
    with conn:
        conn.execute("PRAGMA foreign_keys = ON")
        for suf, cat in to_add.items():
            if any(v.lower() == cat.lower() for v in categories.values()):
                folder_id = conn.execute(
                """
                SELECT id FROM categories
                WHERE LOWER(name) = LOWER(?)
                """, (cat,)).fetchone()
                if folder_id is None:
                    raise LookupError(f"Category {cat!r} missing from database")
                category_id = int(folder_id[0])
            else:
                cur = conn.execute(
                """
                INSERT INTO categories(name)
                VALUES(?)
                """, (cat,),)
                category_id = int(cur.lastrowid)

            conn.execute(
            """
            INSERT INTO suffixes(suffix, category_id)
            VALUES(?, ?)
            ON CONFLICT(suffix) DO UPDATE SET category_id = excluded.category_id
            """, (suf, category_id))
    # return category_id


def delete():
    if not load():
        print("No extensions added yet")
        return 
    while True:
        categories = {i: {k: v} for i, (k, v) in enumerate(load().items(), 1)}
        try:
            toDelete = input("ID to delete (q to exit): " ).strip()
            if toDelete == "q":
                break
            elif int(toDelete) not in categories:
                raise ValueError("Error: ID not in the list")
        except ValueError as e:
            print(e)
        else:
            new_categories = {ky: vl for k, v in categories.items() if k != int(toDelete) for ky, vl in v.items()}
            save(new_categories)
            display()


def run_category_flow():
    with sqlite3.Connection(database) as conn:
        
        while True:
            categories = load(conn)
            display(categories)
            print("""
    1. Add
    2. Delete
    3. Exit
    """)    
            try:
                choice = input("Choice: ").strip()
                if choice not in ['1', '2', '3']:
                    raise ValueError("Must be 1, 2, and 3")
                if choice == '3':
                    return False
            except ValueError as e:
                print(e)
            else:
                if int(choice) == 1:
                    ext = add(categories)
                    if ext == []:
                        continue
                    try:
                        save(ext, conn, categories)
                    except sqlite3.Error as e:
                        print(e)
                elif int(choice) == 2:
                    delete()


#Fix return of save
#Implement update in the future for fun