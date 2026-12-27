"""Remembers what a person thinks about an answer. This is the only place where OpsLens writes."""

import os
import sqlite3
from contextlib import closing
from datetime import UTC, datetime

from opslens.fixtures import ROOT

FILE = os.environ.get("OPSLENS_REVIEWS", str(ROOT / "reviews.db"))
TABLE = """CREATE TABLE IF NOT EXISTS reviews (
    incident_id TEXT, agrees INTEGER, note TEXT, written_at TEXT)"""


def connect() -> closing:
    connection = sqlite3.connect(FILE)
    connection.row_factory = sqlite3.Row
    connection.execute(TABLE)
    return closing(connection)


def save(incident_id: str, agrees: bool, note: str) -> None:
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    with connect() as connection, connection:
        connection.execute(
            "INSERT INTO reviews VALUES (?, ?, ?, ?)", (incident_id, agrees, note, now)
        )


def load(incident_id: str) -> list[sqlite3.Row]:
    """Return the reviews of one incident, the newest first. Nothing is ever overwritten."""
    with connect() as connection:
        query = "SELECT * FROM reviews WHERE incident_id = ? ORDER BY rowid DESC"
        return connection.execute(query, (incident_id,)).fetchall()
