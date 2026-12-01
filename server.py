"""Read-only synthetic evidence lookup; no network entry point."""

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Annotated, Literal

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from pydantic import BaseModel, Field


class Evidence(BaseModel):
    status: Literal["found"] = "found"
    record_id: str
    excerpt: str
    source: str


class NotFound(BaseModel):
    status: Literal["not_found"] = "not_found"
    record_id: str


class FixtureError(ValueError):
    """Configured fixture is absent, unreadable, or has an invalid schema."""


QUERY = "SELECT record_id, excerpt, source FROM evidence WHERE record_id = ?"


def _lookup(database: Path, record_id: str) -> Evidence | NotFound:
    if not database.is_file():
        raise FixtureError("fixture_missing")
    try:
        # as_uri escapes filename delimiters; mode=ro never creates a database.
        with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as db:
            row = db.execute(QUERY, (record_id,)).fetchone()
    except sqlite3.Error as exc:
        raise FixtureError("fixture_invalid") from exc
    if row is None:
        return NotFound(record_id=record_id)
    if not all(isinstance(value, str) for value in row):
        raise FixtureError("fixture_invalid")
    return Evidence(record_id=row[0], excerpt=row[1], source=row[2])


def create_server(database: Path) -> FastMCP:
    """Bind one operator-configured fixture, never a caller-supplied path."""
    database = database.resolve()
    _lookup(database, "")  # Fail early, without creating a missing fixture.
    mcp = FastMCP("Synthetic evidence")

    @mcp.tool
    def get_evidence(
        record_id: Annotated[str, Field(strict=True)],
    ) -> Evidence | NotFound:
        """Look up a literal synthetic ID; return found or not_found."""
        try:
            return _lookup(database, record_id)
        except FixtureError as exc:
            raise ToolError(str(exc)) from exc

    return mcp
