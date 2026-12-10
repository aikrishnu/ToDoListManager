"""Stage 1: a console To Do List Manager.  Run with:  python main.py"""

from datetime import date

from models import PRIORITIES, TodoList

def ask_int(prompt):
    """Ask for a whole number; return None if the user typed something else."""
    text = input(prompt).strip()
    if text.isdigit():
        return int(text)
    print("Please enter a number.")
    return None

def ask_due_date():
    """Ask for a due date as YYYY-MM-DD; blank means no due date."""
    while True:
        text = input("Due date (YYYY-MM-DD, or press Enter to skip): ").strip()
        if not text:
            return None
        try:
            return date.fromisoformat(text)
        except ValueError:
            print("That is not a valid date. Example: 2026-12-31")

def ask_priority():
    """Ask for a priority; blank means medium."""
    while True:
        text = input(f"Priority ({'/'.join(PRIORITIES)}, Enter for medium): ").strip().lower()
        if not text:
            return "medium"
        if text in PRIORITIES:
            return text
        print(f"Please enter one of: {', '.join(PRIORITIES)}.")

def show(tasks, empty_message):
    """Print each task in a list, or show a message when the list is empty."""
    if not tasks:
        print(empty_message)
        return
    else:
        print(f"=== {len(tasks)} task(s) ===")
        for task in tasks:
            print(task)
        return


def add_task(todo):
    """Prompt for task details and add the task to the given to-do list."""
    title = input("Task title: ")
    priority = ask_priority()
    # priority = input(f"Priority ({'/'.join(PRIORITIES)}, Enter for medium): ").strip().lower() or "medium"
    due = ask_due_date()
    try:
        task = todo.add(title, priority, due)
        print(f"Added: {task}")
    except ValueError as error:
        print(f"Could not add task: {error}")


def change_task(todo, action, past_tense):
    """Show available tasks, ask for an ID, and apply the requested action."""
    #print(todo, action, past_tense)
    show(todo.all_tasks(), "No tasks yet.")
    task_id = ask_int("Task number: ")
    if task_id is None:
        return
    try:
        task = action(task_id)
        print(f"{past_tense}: {task.title}")
    except ValueError as error:
        print(error)

def main():
    """Run the interactive menu until the user chooses to quit."""
    todo = TodoList()
    menu = """
        === To Do List Manager ===
        1. Add a task
        2. Show open tasks
        3. Complete a task
        4. Reopen a completed task
        5. Delete a task
        6. Show completed tasks
        7. Search tasks
        0. Quit
        """
    while True:
        print(menu)
        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_task(todo)
        elif choice == "2":
            show(todo.open_tasks(), "Nothing to do. Add your first task!")
        elif choice == "3":
            change_task(todo, todo.complete, "Completed")
        elif choice == "4":
            change_task(todo, todo.reopen, "Reopened")
        elif choice == "5":
            change_task(todo, todo.delete, "Deleted")
        elif choice == "6":
            show(todo.completed_tasks(), "No completed tasks yet.")
        elif choice == "7":
            text = input("Search for: ")
            show(todo.search(text), f"No tasks match '{text}'.")
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Please choose a number from the menu.")


if __name__ == "__main__":
    main()
