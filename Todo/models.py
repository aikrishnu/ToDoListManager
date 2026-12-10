"""Stage 1: the 'brain' of the app. No input() or print() calls for menus here,
so the same code can be reused later by Streamlit, a database, or an API."""

from datetime import date

PRIORITIES = ("low", "medium", "high")
MAX_TITLE_LENGTH = 200

class Task:
    """Store one task's details and provide task-specific status and display behavior."""

    def __init__(self, task_id, title, priority="medium", due=None):
        """Create a task after validating its title and priority."""
        title = title.strip()
        if not title:
            raise ValueError("Title is required.")
        if len(title) > MAX_TITLE_LENGTH:
            raise ValueError(f"Title must be at most {MAX_TITLE_LENGTH} characters.")
        if priority not in PRIORITIES:
            raise ValueError(f"Priority must be one of: {', '.join(PRIORITIES)}.")

        self.id = task_id
        self.title = title
        self.priority = priority
        self.due = due              # a datetime.date or None
        self.done = False
        self.created = date.today()
        self.completed_on = None    # set when the task is completed

    def is_overdue(self):
        """Return whether this unfinished task has a due date before today."""
        return (not self.done) and self.due is not None and self.due < date.today()

    def __str__(self):
        """Return a readable one-line summary of the task and its status."""
        box = "[x]" if self.done else "[ ]"
        details = [self.priority]
        if self.due:
            details.append(f"due {self.due.isoformat()}")
        if self.is_overdue():
            details.append("OVERDUE")
        return f"{box} {self.id}. {self.title}  ({', '.join(details)})"

class TodoList:
    """Manage tasks in memory and provide operations for finding and filtering them."""

    def __init__(self):
        """Start with an empty task list and IDs beginning at 1."""
        self.tasks = []      # a plain Python list of Task objects
        self._next_id = 1

    def add(self, title, priority="medium", due=None):
        """Create, store, and return a task using the next available ID."""
        task = Task(self._next_id, title, priority, due)
        self.tasks.append(task)
        self._next_id += 1
        return task

    def find(self, task_id):
        """Return the task with the given ID, or raise ValueError if it is missing."""
        for task in self.tasks:
            if task.id == task_id:
                return task
        raise ValueError(f"No task with id {task_id}.")

    def complete(self, task_id):
        """Mark the identified task complete and record today's completion date."""
        task = self.find(task_id)
        task.done = True
        task.completed_on = date.today()
        return task

    def reopen(self, task_id):
        """Mark the identified task unfinished and clear its completion date."""
        task = self.find(task_id)
        task.done = False
        task.completed_on = None
        return task

    def delete(self, task_id):
        """Remove and return the task with the given ID."""
        task = self.find(task_id)
        self.tasks.remove(task)
        return task

    def all_tasks(self):
        """Return all tasks, earliest due date first and undated tasks last."""
        return sorted(self.tasks, key=lambda t: (t.due is None, t.due or date.max))

    def open_tasks(self):
        """Return unfinished tasks, earliest due date first and undated tasks last."""
        open_list = [t for t in self.tasks if not t.done]
        return sorted(open_list, key=lambda t: (t.due is None, t.due or date.max))

    def completed_tasks(self):
        """Return finished tasks with the most recently completed task first."""
        done_list = [t for t in self.tasks if t.done]
        return sorted(done_list, key=lambda t: t.completed_on, reverse=True)

    def search(self, text):
        """Return tasks whose titles contain the search text, ignoring case."""
        text = text.lower()
        return [t for t in self.tasks if text in t.title.lower()]