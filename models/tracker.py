"""Tracker: the facade that ties users, projects and tasks together."""
from models.project import Project
from models.task import Task
from models.user import User
from utils.storage import load_json, save_json


class Tracker:
    """Holds all users and handles lookups, relationships and persistence."""

    def __init__(self, path):
        """Create a tracker backed by the JSON file at `path`."""
        self.path = path
        self.users = []

    # ---------- persistence ----------
    @classmethod
    def load(cls, path):
        """Load a tracker from disk (empty tracker if file missing/corrupt)."""
        User.reset_counter()
        Project.reset_counter()
        Task.reset_counter()
        tracker = cls(path)
        data = load_json(path)
        for u in data.get("users", []):
            try:
                tracker.users.append(User.from_dict(u))
            except (KeyError, ValueError, TypeError) as exc:
                print(f"Warning: skipped malformed user record ({exc}).")
        return tracker

    def save(self):
        """Write all data to disk."""
        save_json(self.path, {"users": [u.to_dict() for u in self.users]})

    # ---------- lookups ----------
    def get_user(self, name):
        """Find a user by name (case-insensitive) or raise ValueError."""
        for u in self.users:
            if u.name.lower() == name.strip().lower():
                return u
        raise ValueError(f"User not found: {name!r}")

    def get_project(self, title):
        """Find a project by title (case-insensitive) or raise ValueError."""
        for u in self.users:
            for p in u.projects:
                if p.title.lower() == title.strip().lower():
                    return p
        raise ValueError(f"Project not found: {title!r}")

    def all_projects(self):
        """Return every project across all users."""
        return [p for u in self.users for p in u.projects]

    # ---------- commands ----------
    def add_user(self, name, email=""):
        """Create a user; names must be unique."""
        if any(u.name.lower() == name.strip().lower() for u in self.users):
            raise ValueError(f"User already exists: {name!r}")
        user = User(name, email)
        self.users.append(user)
        return user

    def add_project(self, user_name, title, description="", due_date=""):
        """Create a project for a user; titles must be unique."""
        user = self.get_user(user_name)
        if any(p.title.lower() == title.strip().lower() for p in self.all_projects()):
            raise ValueError(f"Project already exists: {title!r}")
        project = Project(title, description, due_date)
        user.add_project(project)
        return project

    def edit_project(self, title, new_title=None, description=None, due_date=None):
        """Update fields of an existing project."""
        project = self.get_project(title)
        if new_title is not None:
            project.title = new_title
        if description is not None:
            project.description = description
        if due_date is not None:
            project.due_date = due_date
        return project

    def add_task(self, project_title, title, assignees=None):
        """Add a task to a project, optionally assigning contributors."""
        project = self.get_project(project_title)
        names = [self.get_user(n).name for n in (assignees or [])]
        return project.add_task(Task(title, names))

    def _task(self, project_title, task_id):
        """Return (project, task) or raise ValueError."""
        project = self.get_project(project_title)
        task = project.get_task(task_id)
        if task is None:
            raise ValueError(f"Task {task_id} not found in {project.title!r}")
        return project, task

    def assign_task(self, project_title, task_id, user_name):
        """Add a contributor to a task."""
        _, task = self._task(project_title, task_id)
        task.assign(self.get_user(user_name).name)
        return task

    def complete_task(self, project_title, task_id):
        """Mark a task complete."""
        _, task = self._task(project_title, task_id)
        task.complete()
        return task

    def search_projects(self, query):
        """Return projects whose title or description contains `query`."""
        q = query.strip().lower()
        return [
            p for p in self.all_projects()
            if q in p.title.lower() or q in p.description.lower()
        ]
