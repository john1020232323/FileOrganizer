import file_mover
import sqlite3

from category_manager import load
from typing import Callable
from dataclasses import dataclass, field
from file_mover import destination
from pathlib import Path

from pathlib import Path
import sys

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent

database = BASE_DIR / "categories.db"


@dataclass
class MoveDecision:
    organize_files: bool
    move_no_ext: bool = False


@dataclass
class Files:
    directory: Path
    numfiles: int = 0
    folders: list[str] = field(default_factory=list)
    supported: list[str] = field(default_factory=list)
    unsupported: list[str] = field(default_factory=list)
    no_extension: list[str] = field(default_factory=list)


def details(
    path: Path,
    categories: dict    
) -> Files:
    files = Files(directory = path)
    for sub in path.iterdir():
        suffix = "".join(sub.suffixes)
        files.numfiles += 1
        if sub.is_dir():
            files.folders.append(sub.name)
        elif sub.is_file():
            if suffix in categories.keys():
                files.supported.append(sub.name)
                continue
            if not suffix:
                files.no_extension.append(sub.name)
                continue
            files.unsupported.append(sub.name)
    return files


def show_details(files : Files, items : dict) -> Path:
    print(f'''
    =====SUMMARY=====    
    PATH: {files.directory}
    FILES/FOLDERS: {files.numfiles}

    FOLDERS: {len(files.folders)}
    {items['folder'].strip()}

    UNSUPPORTED FILES FOR MOVING: {len(files.unsupported)}
    {items['unsupported'].strip()}

    SUPPORTED FILES FOR MOVING: {len(files.supported)}
    {items['supported'].strip()}

    NO EXTENSION FILES: {len(files.no_extension)}
    {items['no_extension'].strip()}
    ''')
    return files.directory


def check_if_move(
        input_fn: Callable[[str], str]=input,
        print_fn: Callable[..., None]=print,
        move_fn: Callable[[Path, str], object] = destination
    ) -> MoveDecision:
    while True:
        choice = input_fn("\nOrganize (Y/N)? ").strip().lower()
        if choice == "n":
            return MoveDecision(organize_files=False)
        if choice == "y":
            choice2 = input_fn("\nMove files with no extension (Y/N)? ").strip().lower()
            if choice2 not in ['y', 'n']:
                print_fn("Invalid Input")
                continue
            return MoveDecision(organize_files=True, move_no_ext=(choice2 == "y"))
        print_fn("Invalid Input")


def forloop_display(files : Files) -> dict:
    items = {
        'folder': "",
        'unsupported': "",
        'supported': "",
        'no_extension': "",
        }
    for i, folders in enumerate(files.folders, 1):
        items['folder'] += f"    {i}. {folders}\n"
    for i, unsupported in enumerate(files.unsupported, 1):
        items['unsupported'] += f"    {i}. {unsupported}\n"
    for i, supported in enumerate(files.supported, 1):
        items['supported'] += f"    {i}. {supported}\n"
    for i, noext in enumerate(files.no_extension, 1):
        items['no_extension'] += f"    {i}. {noext}\n"
    return items


def parse_path_input(raw: str, is_dir=Path.is_dir) -> tuple[str, Path | None]:
    cleaned_string = raw.strip().lower()
    if cleaned_string == "q":
        return("quit", None)
    candidate = Path(raw.strip())
    if is_dir(candidate):
        return("valid", candidate)
    return("invalid", candidate)


def prompt_for_path(input_fn = input, print_fn = print) -> Path | None:
    while True:
        status, candidate = parse_path_input(input_fn("Path ('q' to exit): "))
        if status == "quit":
            return None
        elif status == "valid":
            return candidate
        print_fn(f"{candidate} cannot be found or isnt a valid directory")


def run_analysis_flow() -> bool:
    path = prompt_for_path()
    if path is None:
        return None

    try:
        with sqlite3.Connection(database) as conn:
            categories = load(conn)
    except sqlite3.Error as e:
        print(e)
        return False

    files = details(path, categories)
    items = forloop_display(files)
    path = show_details(files, items)
    decision = check_if_move()
    if decision.organize_files == True:
        dest = file_mover.destination()
        if dest:
            move_result = file_mover.move(dest, path, decision.move_no_ext, categories)
            if isinstance(move_result, tuple):
                moved, new_path = move_result
                file_mover.result(moved, new_path)
                return True
            elif isinstance(move_result, bool):
                print("Nothing has been moved")
    return False
    
    