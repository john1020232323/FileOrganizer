import shutil
import threading
import time
import sys

from category_manager import load
from pathlib import Path
from dataclasses import dataclass
from typing import Callable, Iterable


def global_loading_screen(global_stop_signal):
    timed_out = not global_stop_signal.wait(timeout=5)

    if timed_out:
        print("\n==================================================")
        print("[BATCH NOTICE: Processing a very large folder...]")
        print("==================================================")
        

def file_loading_screen(file_stop_signal, filename):
    timed_out = not file_stop_signal.wait(timeout=5)

    if timed_out:
        print(f"Large file detected: {filename}")
        animation = ["|", "/", "--", "\\"]
        idx = 0
        while not file_stop_signal.is_set():
            sys.stdout.write(f"\rMoving {filename}... {animation[idx % len(animation)]}")
            sys.stdout.flush()
            idx += 1
            time.sleep(0.1)
        sys.stdout.write("\r" + " " * 40 + "\r")
        sys.stdout.flush()

                                    
def folder_names(
    categories : dict[str, str], 
    choice : bool, #choice is from MoveDecision of folder_analyzer.py
    source : Path, 
    iter_fn : Callable[[Path], Iterable[Path]] = Path.iterdir
) -> set[str]:
    names = []
    for file_name in iter_fn(source):
        if not file_name.is_file():
            continue
        suffix = "".join(file_name.suffixes).lower()
        if choice and suffix == "":
            names.append("No Extension")
        elif suffix in categories:
            names.append(categories[suffix])
    return set(names)


def create_folder(path: Path, names: set) -> list:
    created = []
    for v in names:
        target = Path(path / "Organized" / v)
        target.mkdir(parents=True, exist_ok=True)
        created.append(v)
    return created


def move(
        new_path : Path, 
        source : Path, 
        choice : bool, #From MoveDecision of folder_analyzer.py
        categories : dict,
        print_fn : Callable[..., None] = print,
        create_folder_fn : Callable[[Path, str], list] = create_folder,
        iter_fn : Callable[[Path], Iterable[Path]] = Path.iterdir,
        move_fn : Callable[[Path, Path], object] = shutil.move,
        ) -> bool | tuple[list[dict[str,str]], Path]:
    names = folder_names(categories, choice, source)
    create_folder_fn(new_path, names)
    moved = []

    global_stop_signal = threading.Event()
    global_thread = threading.Thread(target=global_loading_screen, args=(global_stop_signal,))
    global_thread.start()
    try:
        for file in iter_fn(source):
            if not file.is_file():
                continue

            suffix = "".join(file.suffixes)
            base_name = file.name.removesuffix(suffix) if suffix else file.name
            category = "No Extension" if suffix == "" and choice == True else categories.get(suffix, "Unknown")
            if suffix not in categories and (suffix != "" or choice == "n"):
                continue    
            num = 1

            while True:
                if num == 1:
                    destination = new_path / "Organized" / category / file.name
                if not destination.resolve().exists():
                    file_stop_signal = threading.Event()
                    file_thread = threading.Thread(target=file_loading_screen, args=(file_stop_signal, file.name))
                    file_thread.start()
                    try:
                        move_fn(file.resolve(), destination.resolve())
                    except FileNotFoundError:
                        print_fn("Error: File not found")
                    else:
                        moved.append({file.name: category})
                    finally:
                        file_stop_signal.set()
                        file_thread.join()
                    break
                num += 1
                destination = new_path / "Organized" / category / f"{base_name}_{num}{suffix}"
    finally:
        global_stop_signal.set()
        global_thread.join()
    if not moved:
        return False
    return moved, new_path


def result(moved: list, new_path: Path) -> None:
    print(f"\nDestination path: {new_path}")
    for i, item in enumerate(moved, 1):
        for k, v in item.items():
            print(f"{i}. {k} -> {v}")


def destination(
        input_fn: Callable[[str], str] = input, 
        print_fn: Callable[..., None] = print,
        ) -> Path | bool:
    while True:
        raw_destination = input_fn("\nDestination Path (q to exit): ").strip()
        if raw_destination == 'q':
            return False
        new_path = Path(raw_destination)
        if not new_path.exists() or not new_path.is_dir():
            print_fn("Path/Directory does not exists")
            continue
        return new_path