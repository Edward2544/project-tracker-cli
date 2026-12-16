"""User model (a Person who owns projects)."""
from models.person import Person


class User(Person):
    """A user who owns one or more projects (one-to-many)."""

    _next_id = 1  # class attribute: ID counter

    def __init__(self, name, email="", user_id=None):
        """Create a user, auto-assigning an ID if none is given."""
        super().__init__(name, email)
        if user_id is None:
            user_id = User._next_id
        self.id = user_id
        User._next_id = max(User._next_id, user_id + 1)
        self.projects = []

    def add_project(self, project):
        """Attach a project to this user."""
        project.owner = self.name
        self.projects.append(project)

    @classmethod
    def reset_counter(cls, value=1):
        """Reset the ID counter (used when loading data and in tests)."""
        cls._next_id = value

    def to_dict(self):
        """Serialise to a JSON-friendly dict (projects nested)."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "projects": [p.to_dict() for p in self.projects],
        }

    @classmethod
    def from_dict(cls, data):
        """Rebuild a User (and its projects) from a dict."""
        from models.project import Project

        user = cls(data["name"], data.get("email", ""), data.get("id"))
        for p in data.get("projects", []):
            user.add_project(Project.from_dict(p))
        return user

    def __repr__(self):
        """Debug form."""
        return f"User(id={self.id}, name={self.name!r}, projects={len(self.projects)})"
