"""Project model."""
from datetime import datetime

from models.task import Task


class Project:
    """A project belonging to a user, containing many tasks (one-to-many)."""

    _next_id = 1

    def __init__(self, title, description="", due_date="", project_id=None, owner=""):
        """Create a project. due_date must be YYYY-MM-DD or blank."""
        self.title = title
        self.description = description or ""
        self.due_date = due_date
        if project_id is None:
            project_id = Project._next_id
        self.id = project_id
        Project._next_id = max(Project._next_id, project_id + 1)
        self.owner = owner
        self.tasks = []

    @property
    def title(self):
        """Project title (never empty)."""
        return self._title

    @title.setter
    def title(self, value):
        """Validate and set the title."""
        value = (value or "").strip()
        if not value:
            raise ValueError("Project title cannot be empty.")
        self._title = value

    @property
    def due_date(self):
        """Due date as a YYYY-MM-DD string ('' if unset)."""
        return self._due_date

    @due_date.setter
    def due_date(self, value):
        """Validate the date format."""
        value = (value or "").strip()
        if value:
            try:
                datetime.strptime(value, "%Y-%m-%d")
            except ValueError:
                raise ValueError("Due date must be in YYYY-MM-DD format.") from None
        self._due_date = value

    def add_task(self, task):
        """Add a task to this project."""
        self.tasks.append(task)
        return task

    def get_task(self, task_id):
        """Return the task with the given ID, or None."""
        return next((t for t in self.tasks if t.id == task_id), None)

    @property
    def progress(self):
        """Return (completed, total) task counts."""
        done = sum(1 for t in self.tasks if t.status == Task.COMPLETE)
        return done, len(self.tasks)

    @classmethod
    def reset_counter(cls, value=1):
        """Reset the ID counter."""
        cls._next_id = value

    def to_dict(self):
        """Serialise to a dict."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "tasks": [t.to_dict() for t in self.tasks],
        }

    @classmethod
    def from_dict(cls, data):
        """Rebuild a Project from a dict."""
        project = cls(
            data["title"],
            data.get("description", ""),
            data.get("due_date", ""),
            data.get("id"),
        )
        for t in data.get("tasks", []):
            project.add_task(Task.from_dict(t))
        return project

    def __str__(self):
        """Human-readable form."""
        done, total = self.progress
        return f"{self.title} (due {self.due_date or 'n/a'}) [{done}/{total} tasks done]"

    def __repr__(self):
        """Debug form."""
        return f"Project(id={self.id}, title={self.title!r}, owner={self.owner!r})"
