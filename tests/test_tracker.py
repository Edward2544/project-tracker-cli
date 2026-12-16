"""Unit tests for models, persistence and the CLI."""
import contextlib
import io
import os
import tempfile
import unittest

import main
from models import Project, Task, Tracker, User


class BaseCase(unittest.TestCase):
    """Creates a temp data file for each test."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "data.json")
        self.tracker = Tracker.load(self.path)

    def tearDown(self):
        self.tmp.cleanup()


class TestModels(BaseCase):
    def test_user_validation(self):
        with self.assertRaises(ValueError):
            User("   ")
        with self.assertRaises(ValueError):
            User("Alex", "not-an-email")

    def test_id_counters(self):
        a, b = self.tracker.add_user("A"), self.tracker.add_user("B")
        self.assertEqual((a.id, b.id), (1, 2))

    def test_due_date_validation(self):
        with self.assertRaises(ValueError):
            Project("X", due_date="12/31/2026")
        self.assertEqual(Project("X", due_date="2026-12-31").due_date, "2026-12-31")

    def test_task_status(self):
        t = Task("t")
        t.complete()
        self.assertEqual(t.status, Task.COMPLETE)
        with self.assertRaises(ValueError):
            t.status = "bogus"

    def test_str_methods(self):
        self.assertIn("Alex", str(User("Alex", "a@x.com")))
        self.assertIn("unassigned", str(Task("t")))


class TestTracker(BaseCase):
    def setUp(self):
        super().setUp()
        self.tracker.add_user("Alex", "alex@x.com")
        self.tracker.add_user("Sam")
        self.tracker.add_project("Alex", "CLI Tool", "A tracker")

    def test_duplicates_rejected(self):
        with self.assertRaises(ValueError):
            self.tracker.add_user("alex")
        with self.assertRaises(ValueError):
            self.tracker.add_project("Sam", "cli tool")

    def test_unknown_user_or_project(self):
        with self.assertRaises(ValueError):
            self.tracker.add_project("Nobody", "P")
        with self.assertRaises(ValueError):
            self.tracker.add_task("Nope", "t")

    def test_many_to_many_contributors(self):
        t = self.tracker.add_task("CLI Tool", "Build", ["Alex", "Sam"])
        self.assertEqual(t.assigned_to, ["Alex", "Sam"])
        self.tracker.assign_task("CLI Tool", t.id, "Sam")  # no duplicate
        self.assertEqual(t.assigned_to.count("Sam"), 1)

    def test_complete_and_progress(self):
        t = self.tracker.add_task("CLI Tool", "Build")
        self.tracker.complete_task("CLI Tool", t.id)
        self.assertEqual(self.tracker.get_project("CLI Tool").progress, (1, 1))

    def test_search(self):
        self.assertEqual(len(self.tracker.search_projects("tracker")), 1)
        self.assertEqual(self.tracker.search_projects("zzz"), [])

    def test_persistence_round_trip(self):
        self.tracker.add_task("CLI Tool", "Build", ["Alex"])
        self.tracker.save()
        loaded = Tracker.load(self.path)
        p = loaded.get_project("CLI Tool")
        self.assertEqual(p.owner, "Alex")
        self.assertEqual(p.tasks[0].assigned_to, ["Alex"])
        # counters continue after load
        self.assertEqual(loaded.add_task("CLI Tool", "Next").id, 2)

    def test_corrupt_file_handled(self):
        with open(self.path, "w") as fh:
            fh.write("{not json")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(Tracker.load(self.path).users, [])


class TestCLI(BaseCase):
    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main.main(["--data-file", self.path, *argv])
        return code, out.getvalue(), err.getvalue()

    def test_full_flow(self):
        self.assertEqual(self.run_cli("add-user", "--name", "Alex")[0], 0)
        self.assertEqual(self.run_cli("add-project", "--user", "Alex",
                                      "--title", "CLI Tool", "--due", "2026-12-31")[0], 0)
        self.assertEqual(self.run_cli("add-task", "--project", "CLI Tool",
                                      "--title", "Implement add-task", "--assign", "Alex")[0], 0)
        code, out, _ = self.run_cli("list-projects", "--user", "Alex")
        self.assertIn("CLI Tool", out)
        self.assertEqual(self.run_cli("complete-task", "--project", "CLI Tool",
                                      "--task-id", "1")[0], 0)
        _, out, _ = self.run_cli("list-tasks", "--project", "CLI Tool")
        self.assertIn("complete", out)

    def test_error_returns_nonzero(self):
        code, _, err = self.run_cli("add-project", "--user", "Ghost", "--title", "X")
        self.assertEqual(code, 1)
        self.assertIn("User not found", err)


if __name__ == "__main__":
    unittest.main()
