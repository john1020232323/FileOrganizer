# File Organizer

A CLI utility in Python for managing file-extension-to-folder mappings, allowing the user to organize files into the folder, backed by SQLite (`categories.db`). Built for explicit control flow, injectable I/O, and straightforward unit testing.

## Current Status

- All core features are working
- Just have to clean up code and test bugs and errors
- Maybe add update in the future and make this into a CLI executable

## Project Layout

- `category_manager.py` — Manages the mapping of extension and folder one-to-many relationship, source code of adding and deleting of extensions to support.
- `categories.db` — Local SQLite database, this is created on startup of the program and is intentionally ignored when pushed.
- `file_mover.py` — Handles Threading, destination path (where the files go), creating folders, and the movement of files.
- `folder_analyzer.py` — Handles the source path (where the files are to be organized), analysis of the folder, connects `file_mover.py` with `folder_analyzer.py`, and organization dwecisions.
- `main.py` — The main file that runs the program.

## Database Model

- `categories`: `id` (primary key), `name` (folder/category name, matched case-insensitively on lookup).
- `suffixes`: `suffix` (unique extension such as `.py` or `.tar.gz`), `category_id` (foreign key referencing `categories.id`).

## Features

- **Adding extensions:** The user can add extensions of files to organize and which folder it would go.
- **Deleting extensions:** The user can enter the name of the extension he wants to delete.
- **Threading:** Loading screen if the folder being analyzed or the file being moved is to big.
- **Exact suffix matching:** All suffixes are different, example: `archive.tar.gz` is different from `notes.gz`.
- **Only creates folders that won't be empty when files move:** Only create the folder if the file it supports is present.
- **You choose the paths:** Freedom to choose which folder you want organized (obviously) and the path where the organized files will go to.

## Running & Testing

```bash
python main.py
pytest
```
