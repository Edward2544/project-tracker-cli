"""Base class for people in the system."""


class Person:
    """A generic person with a validated name and email."""

    def __init__(self, name, email=""):
        """Create a person. Raises ValueError on invalid input."""
        self.name = name
        self.email = email

    @property
    def name(self):
        """The person's name (never empty)."""
        return self._name

    @name.setter
    def name(self, value):
        """Validate and set the name."""
        value = (value or "").strip()
        if not value:
            raise ValueError("Name cannot be empty.")
        self._name = value

    @property
    def email(self):
        """The person's email (may be blank, otherwise must contain '@')."""
        return self._email

    @email.setter
    def email(self, value):
        """Validate and set the email."""
        value = (value or "").strip()
        if value and ("@" not in value or value.startswith("@") or value.endswith("@")):
            raise ValueError(f"Invalid email address: {value!r}")
        self._email = value

    def __str__(self):
        """Human-readable form."""
        return f"{self.name} <{self.email}>" if self.email else self.name
