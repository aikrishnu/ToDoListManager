# Stage 1 Exercises: Console To Do List Manager
 
## Run it - Done.
```bash
python main.py
```
Needs Python 3.8+ and nothing else installed. Note: tasks live only in memory, so they
disappear when you quit. Saving them is Stage 2.
 
## How the code is organized
| File | Job |
|---|---|
| `models.py` | `Task` and `TodoList` classes: all the rules (validation, complete, delete, search) |
| `main.py` | The menu: asks questions, prints results, calls `models.py` |
 
Keep this split. In later stages you will replace `main.py` with a Streamlit page and
`models.py` will keep working unchanged.
 
## Step 0: Understand what you have (30 minutes)
- [ ] Run the app and try every menu option - Done.
- [ ] Try bad input: empty title, a bad date (`2026-13-45`), a task number that doesn't exist- Done.
- [ ] Read `models.py` top to bottom. For each method, say in one sentence what it does - Done.
- [ ] Find where the list comprehension is used and rewrite one as a normal `for` loop - Not able to understand.
 
## Level 1: Small changes
- [ ] Show the task count: "You have 3 open tasks" above the open-task list - Done.
- [ ] Add a **notes** field to `Task` (optional text) and ask for it when adding
- [ ] Add an **edit title** menu option (add `rename(task_id, new_title)` to `TodoList`)
- [ ] Add an **edit priority** option, with the same validation as when adding
- [ ] Show High priority tasks first when two tasks have the same due date
 
## Level 2: Views (matches acceptance criteria AC-3)
- [ ] Add `today_tasks()` to `TodoList`: open tasks due today or overdue, overdue first
- [ ] Add `upcoming_tasks()`: open tasks due in the next 7 days (hint: `timedelta` from `datetime`)
- [ ] Add menu options for Today and Upcoming
- [ ] Add a sort option: by due date, by priority, or by created date
- [ ] Make search also look inside notes
 
## Level 3: Lists (matches AC-2)
- [ ] Add a `list_name` to `Task`, defaulting to `"Inbox"`
- [ ] Add menu options to create a list and to show tasks of one list
- [ ] Use a `dict` to group tasks by list name (`{"Inbox": [...], "Work": [...]}`)
- [ ] Block deleting the Inbox list
 
## Level 4: Check your own work
- [ ] Create `test_models.py` and write tests with plain `assert` statements, for example:
  empty title raises `ValueError`; completing a task sets `done` and `completed_on`;
  deleting a missing id raises `ValueError`
- [ ] Run them with `pytest` (install with `pip install pytest`)
 
## Stage 1 is done when
- [ ] You can add, edit, complete, reopen and delete tasks
- [ ] Empty titles, bad priorities and bad dates are rejected with a clear message
- [ ] Today, Upcoming, Completed views and search work
- [ ] At least five tests pass
 
## What comes next (Stage 2 preview)
Save tasks to a JSON file when you quit and load them when you start. You will learn
`json`, file handling, and converting `date` objects to text and back. `TodoList` will get
`save(path)` and `load(path)` methods; the rest of the app stays the same.
 