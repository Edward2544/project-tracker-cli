"""CLI entry point for the Project Management tool."""
import argparse
import os
import sys

from models import Tracker
from utils import display

DEFAULT_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "data.json")


def build_parser():
    """Define all CLI subcommands."""
    parser = argparse.ArgumentParser(prog="tracker", description="Project management CLI")
    parser.add_argument("--data-file", default=DEFAULT_DATA, help="path to JSON data file")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("add-user", help="create a user")
    p.add_argument("--name", required=True)
    p.add_argument("--email", default="")

    sub.add_parser("list-users", help="list all users")

    p = sub.add_parser("add-project", help="add a project to a user")
    p.add_argument("--user", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--description", default="")
    p.add_argument("--due", default="", help="due date YYYY-MM-DD")

    p = sub.add_parser("list-projects", help="list projects (optionally for one user)")
    p.add_argument("--user")

    p = sub.add_parser("search-projects", help="search projects by title/description")
    p.add_argument("--query", required=True)

    p = sub.add_parser("edit-project", help="edit a project")
    p.add_argument("--project", required=True)
    p.add_argument("--title")
    p.add_argument("--description")
    p.add_argument("--due")

    p = sub.add_parser("add-task", help="add a task to a project")
    p.add_argument("--project", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--assign", nargs="*", default=[], help="user name(s) to assign")

    p = sub.add_parser("assign-task", help="add a contributor to a task")
    p.add_argument("--project", required=True)
    p.add_argument("--task-id", required=True, type=int)
    p.add_argument("--user", required=True)

    p = sub.add_parser("list-tasks", help="list tasks in a project")
    p.add_argument("--project", required=True)

    p = sub.add_parser("complete-task", help="mark a task complete")
    p.add_argument("--project", required=True)
    p.add_argument("--task-id", required=True, type=int)
    return parser


def run(args):
    """Execute the parsed command. Returns True if data changed."""
    tracker = Tracker.load(args.data_file)
    cmd = args.command
    changed = True

    if cmd == "add-user":
        u = tracker.add_user(args.name, args.email)
        display.show(f"Added user: {u}")
    elif cmd == "list-users":
        changed = False
        display.table("Users", ["ID", "Name", "Email", "Projects"],
                      [[u.id, u.name, u.email or "-", len(u.projects)] for u in tracker.users])
    elif cmd == "add-project":
        p = tracker.add_project(args.user, args.title, args.description, args.due)
        display.show(f"Added project '{p.title}' to {args.user}")
    elif cmd == "list-projects":
        changed = False
        projects = tracker.get_user(args.user).projects if args.user else tracker.all_projects()
        display.table("Projects", display.PROJECT_COLUMNS, display.project_rows(projects))
    elif cmd == "search-projects":
        changed = False
        results = tracker.search_projects(args.query)
        display.table(f"Search: {args.query}", display.PROJECT_COLUMNS,
                      display.project_rows(results))
    elif cmd == "edit-project":
        p = tracker.edit_project(args.project, args.title, args.description, args.due)
        display.show(f"Updated project: {p}")
    elif cmd == "add-task":
        t = tracker.add_task(args.project, args.title, args.assign)
        display.show(f"Added task: {t}")
    elif cmd == "assign-task":
        t = tracker.assign_task(args.project, args.task_id, args.user)
        display.show(f"Updated task: {t}")
    elif cmd == "list-tasks":
        changed = False
        project = tracker.get_project(args.project)
        display.table(f"Tasks in {project.title}", ["ID", "Title", "Status", "Assigned to"],
                      [[t.id, t.title, t.status, ", ".join(t.assigned_to) or "-"]
                       for t in project.tasks])
    elif cmd == "complete-task":
        t = tracker.complete_task(args.project, args.task_id)
        display.show(f"Completed: {t}")

    if changed:
        tracker.save()
    return changed


def main(argv=None):
    """Parse arguments and run, reporting errors cleanly."""
    args = build_parser().parse_args(argv)
    try:
        run(args)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
