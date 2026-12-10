"""Stage 1: the 'brain' of the app. No input() or print() calls for menus here,
so the same code can be reused later by Streamlit, a database, or an API."""

from datetime import date

PRIORITIES = ("low", "medium", "high")
MAX_TITLE_LENGTH = 200

class Task:
    def __init__(self, task_id, title, priority="medium", due=None):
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
        return (not self.done) and self.due is not None and self.due < date.today()

    def __str__(self):
        box = "[x]" if self.done else "[ ]"
        details = [self.priority]
        if self.due:
            details.append(f"due {self.due.isoformat()}")
        if self.is_overdue():
            details.append("OVERDUE")
        return f"{box} {self.id}. {self.title}  ({', '.join(details)})"

class TodoList:
    def __init__(self):
        self.tasks = []      # a plain Python list of Task objects
        self._next_id = 1

    def add(self, title, priority="medium", due=None):
        task = Task(self._next_id, title, priority, due)
        self.tasks.append(task)
        self._next_id += 1
        return task

    def find(self, task_id):
        for task in self.tasks:
            if task.id == task_id:
                return task
        raise ValueError(f"No task with id {task_id}.")

    def complete(self, task_id):
        task = self.find(task_id)
        task.done = True
        task.completed_on = date.today()
        return task

    def reopen(self, task_id):
        task = self.find(task_id)
        task.done = False
        task.completed_on = None
        return task

    def delete(self, task_id):
        task = self.find(task_id)
        self.tasks.remove(task)
        return task

    def all_tasks(self):
        """All tasks, earliest due date first; tasks without a due date go last."""
        return sorted(self.tasks, key=lambda t: (t.due is None, t.due or date.max))

    def open_tasks(self):
        """Open tasks, earliest due date first; tasks without a due date go last."""
        open_list = [t for t in self.tasks if not t.done]
        return sorted(open_list, key=lambda t: (t.due is None, t.due or date.max))

    def completed_tasks(self):
        """Completed tasks, most recently completed first."""
        done_list = [t for t in self.tasks if t.done]
        return sorted(done_list, key=lambda t: t.completed_on, reverse=True)

    def search(self, text):
        text = text.lower()
        return [t for t in self.tasks if text in t.title.lower()]