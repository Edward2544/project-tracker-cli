"""Task model."""


class Task:
    """A task inside a project, assignable to many contributors."""

    PENDING = "pending"
    COMPLETE = "complete"
    _next_id = 1

    def __init__(self, title, assigned_to=None, status=PENDING, task_id=None):
        """Create a task. assigned_to is a list of user names (contributors)."""
        self.title = title
        self.status = status
        self.assigned_to = list(assigned_to or [])
        if task_id is None:
            task_id = Task._next_id
        self.id = task_id
        Task._next_id = max(Task._next_id, task_id + 1)

    @property
    def title(self):
        """Task title (never empty)."""
        return self._title

    @title.setter
    def title(self, value):
        """Validate and set the title."""
        value = (value or "").strip()
        if not value:
            raise ValueError("Task title cannot be empty.")
        self._title = value

    @property
    def status(self):
        """'pending' or 'complete'."""
        return self._status

    @status.setter
    def status(self, value):
        """Validate the status value."""
        if value not in (Task.PENDING, Task.COMPLETE):
            raise ValueError(f"Invalid status: {value!r}")
        self._status = value

    def assign(self, user_name):
        """Add a contributor (no duplicates)."""
        if user_name not in self.assigned_to:
            self.assigned_to.append(user_name)

    def complete(self):
        """Mark the task as complete."""
        self.status = Task.COMPLETE

    @classmethod
    def reset_counter(cls, value=1):
        """Reset the ID counter."""
        cls._next_id = value

    def to_dict(self):
        """Serialise to a dict."""
        return {
            "id": self.id,
            "title": self.title,
            "status": self.status,
            "assigned_to": self.assigned_to,
        }

    @classmethod
    def from_dict(cls, data):
        """Rebuild a Task from a dict."""
        return cls(
            data["title"],
            data.get("assigned_to", []),
            data.get("status", cls.PENDING),
            data.get("id"),
        )

    def __str__(self):
        """Human-readable form."""
        who = ", ".join(self.assigned_to) or "unassigned"
        return f"[{self.id}] {self.title} - {self.status} ({who})"

    def __repr__(self):
        """Debug form."""
        return f"Task(id={self.id}, title={self.title!r}, status={self.status!r})"
