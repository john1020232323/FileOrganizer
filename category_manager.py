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
    ) -> None:
    print_fn("\nCATEGORIES AND FOLDER:")
    for i, (k, v) in enumerate(categories.items(), 1):
        print(f'{i}. {k} ---> {v}')


def menu(
    categories : dict[str, str], 
    print_fn : Callable[..., None] = print,
    display_fn: Callable[[dict[str, str]], None] = display
    ) -> None:
    while True:
        if not categories:
            print_fn("\nNo extensions added yet")
            break
        else:
            display_fn(categories)
            if not confirm():
                break

def add(
    input_fn : Callable[[str], None] = input,
    ) -> tuple[str, str]:
    while True:
        try:
            ext = input("\nExtension (q to exit): ").strip()
            if ext == "q":
                return False
            if validate_ext:
                folder = input("Folder: ").title().strip()
            else:
                continue
        except ValueError as e:
            print(e)
        else:
            return ext, folder
        #Points to save and display

def validate_ext(
    ext : str,
    extensions : dict, 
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

def save(
    suffix : str,
    category : str, 
    conn : sqlite3.Connection,
    categories : dict[str, str],
    ) -> int:

    target = category.lower()
    with conn:
        conn.execute("PRAGMA foreign_keys = ON")
        if any(v.lower() == target for v in categories.values()):
            folder_id = conn.execute(
            """
            SELECT id FROM categories
            WHERE LOWER(name) = LOWER(?)
            """, (category,)).fetchone()
            if folder_id is None:
                raise LookupError(f"Category {category!r} missing from database")
            category_id = int(folder_id[0])
        else:
            cur = conn.execute(
            """
            INSERT INTO categories(name)
            VALUES(?)
            """, (category,),)
            category_id = int(cur.lastrowid)

        conn.execute(
        """
        INSERT INTO suffixes(suffix, category_id)
        VALUES(?, ?)
        ON CONFLICT(suffix) DO UPDATE SET category_id = excluded.category_id
        """, (suffix, category_id))
    return category_id


def confirm():
    action = choose_action()
    if not action:
        return False
    else:
        while True:
            choice = input(f"{action.__name__.title()} extension (Y/N)? ").lower().strip()
            if choice == 'y':
                action()
                return True
            elif choice == "n":
                break
            else:
                print("Must be Y or N")

def choose_action():
    while True:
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
                return add
            else:
                return delete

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
    pass
    categories = load()
    menu(categories)



#Fix return of save
#Implement update in the future for fun