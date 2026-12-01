"""Create a new synthetic fixture, refusing to replace an existing file."""

import sqlite3
from contextlib import closing
from pathlib import Path

RECORDS = [
    ("demo-001", "Synthetic trial recorded twelve blue widgets.", "synthetic:widgets"),
    ("demo-002", "Synthetic trial recorded seven green widgets.", "synthetic:widgets"),
]


def seed(database: Path) -> None:
    with database.open("xb"):
        pass
    with closing(sqlite3.connect(database)) as db, db:
        db.execute(
            "CREATE TABLE evidence (record_id TEXT PRIMARY KEY, "
            "excerpt TEXT NOT NULL, source TEXT NOT NULL)"
        )
        db.executemany("INSERT INTO evidence VALUES (?, ?, ?)", RECORDS)
