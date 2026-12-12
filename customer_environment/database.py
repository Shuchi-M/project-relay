"""
Database layer for the simulated HR onboarding portal.

Stores employee records in a local SQLite file (portal.db).
This represents the customer's internal data store; Relay never
touches it directly, only through the portal's web page.
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

# The database file sits next to this file, inside customer_environment/
DB_PATH = Path(__file__).parent / "portal.db"


@contextmanager
def get_connection():
    """Open a database connection, commit on success, and always close it."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us read columns by name
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Create the employees table if it doesn't exist yet."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS employees (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                name        TEXT NOT NULL,
                email       TEXT NOT NULL UNIQUE,
                department  TEXT NOT NULL,
                job_title   TEXT NOT NULL,
                created_at  TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def add_employee(name: str, email: str, department: str, job_title: str) -> None:
    """Insert one employee record. Raises sqlite3.IntegrityError on a duplicate email."""
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO employees (name, email, department, job_title) VALUES (?, ?, ?, ?)",
            (name, email, department, job_title),
        )


def list_employees() -> list[dict]:
    """Return all employees, newest first."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, name, email, department, job_title, created_at "
            "FROM employees ORDER BY id DESC"
        ).fetchall()
    return [dict(row) for row in rows]