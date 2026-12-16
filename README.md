# Project Management CLI

A command-line tool for managing users, projects and tasks, with data saved to a local JSON file.

## Features
- Create and list users (`User` extends `Person`)
- Add projects to users (one-to-many: user -> projects)
- Add tasks to projects (one-to-many: project -> tasks)
- Assign several contributors to a task (many-to-many: users <-> tasks)
- Complete tasks, edit projects, search projects
- JSON persistence with handling for missing or corrupt files
- Pretty tables via [`rich`](https://pypi.org/project/rich/) (falls back to plain text if not installed)

## Project structure
```
main.py            CLI entry point (argparse)
models/            Person, User, Project, Task, Tracker
utils/             storage.py (JSON I/O), display.py (rich output)
data/data.json     persisted data
tests/             unit tests
```

## Setup
Requires Python 3.10+.

```bash
# Option A: pipenv
pipenv install
pipenv shell

# Option B: pip
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage
```bash
python main.py add-user --name "Alex" --email alex@example.com
python main.py list-users

python main.py add-project --user "Alex" --title "CLI Tool" --description "Project tracker" --due 2026-12-31
python main.py list-projects --user "Alex"
python main.py list-projects
python main.py search-projects --query "tracker"
python main.py edit-project --project "CLI Tool" --due 2027-01-15

python main.py add-user --name "Sam"
python main.py add-task --project "CLI Tool" --title "Implement add-task" --assign Alex Sam
python main.py assign-task --project "CLI Tool" --task-id 1 --user Sam
python main.py list-tasks --project "CLI Tool"
python main.py complete-task --project "CLI Tool" --task-id 1
```
Use `--data-file PATH` before the command to use a different JSON file. Run `python main.py -h` or `python main.py <command> -h` for help.

## Tests
```bash
python -m unittest discover -v
```

## Known issues / limitations
- Names and project titles are matched case-insensitively and must be unique.
- No delete commands yet.
- No file locking, so avoid running two commands at the same time.
- Task IDs are unique across the whole system, not per project.

## Getting the code
```bash
git clone https://github.com/Edward2544/project-tracker-cli.git
cd project-tracker-cli
```

## Sample output

## Author
Edward2544
