"""JSON file I/O helpers with error handling."""
import json
import os


def load_json(path):
    """Load JSON from `path`. Returns {} if the file is missing or malformed."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        print(f"Warning: {path} is not valid JSON; starting with empty data.")
        return {}


def save_json(path, data):
    """Write `data` as pretty JSON, creating parent folders if needed."""
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
