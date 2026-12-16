"""Output helpers. Uses `rich` for tables when installed, else plain text."""
try:
    from rich.console import Console
    from rich.table import Table

    _console = Console()
    HAS_RICH = True
except ImportError:  # graceful fallback
    HAS_RICH = False


def show(message):
    """Print a message."""
    if HAS_RICH:
        _console.print(message)
    else:
        print(message)


def table(title, columns, rows):
    """Print a table (rich if available, otherwise aligned plain text)."""
    if not rows:
        show(f"{title}: nothing to show.")
        return
    rows = [[str(c) for c in r] for r in rows]
    if HAS_RICH:
        t = Table(title=title)
        for col in columns:
            t.add_column(col)
        for r in rows:
            t.add_row(*r)
        _console.print(t)
        return
    widths = [max(len(c), *(len(r[i]) for r in rows)) for i, c in enumerate(columns)]
    print(title)
    print("  ".join(c.ljust(w) for c, w in zip(columns, widths)))
    print("  ".join("-" * w for w in widths))
    for r in rows:
        print("  ".join(v.ljust(w) for v, w in zip(r, widths)))


def project_rows(projects):
    """Convert projects to table rows."""
    return [
        [p.id, p.title, p.owner, p.due_date or "-", "{}/{}".format(*p.progress)]
        for p in projects
    ]


PROJECT_COLUMNS = ["ID", "Title", "Owner", "Due", "Done"]
