import category_manager
import sqlite3

from sys import exit
from folder_analyzer import run_analysis_flow
from create_database import create_tables

def main():
    while True:
        try:
            create_tables()
            choice = menu()

            if choice == 3:
                print("Exiting program. Goodbye <3")
                exit(0)
        except sqlite3.Error as e:
            print(f"\nWARNING: DATABASE ERROR: {e}")
            return
        except ValueError as e:
            print(f"\n[Invalid input] {e}")
        else:
            match choice:
                case 1:
                    print("\nTHIS OPTION LET'S YOU ANALYZE A FOLDER AND DECIDE WETHER TO ORGANIZE FILES")
                    run_analysis_flow()
                case 2:
                    print("\nMANAGE EXTENSIONS")
                    category_manager.run_category_flow()


def menu() -> int:
    print(f"""
===FILE ORGANIZER===
1. Analyze Folder
2. Extensions
3. Exit
""")
    user_input = input("Choice (1-3): ").strip()
    if not user_input.isdigit():
        raise ValueError("Please enter a valid number (digits only).")

    choice = int(user_input)
    if choice not in (1,2,3):
        raise ValueError("Please choose a number from 1 to 3.")
    
    return choice


if __name__ == "__main__":
    main()