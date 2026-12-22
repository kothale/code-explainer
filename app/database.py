import json
import sqlite3
from contextlib import closing

from app.config import get_settings

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS snippets (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    language   TEXT NOT NULL,
    code       TEXT NOT NULL,
    result     TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
)
"""


def connect() -> sqlite3.Connection:
    connection = sqlite3.connect(get_settings().database_path)
    connection.row_factory = sqlite3.Row
    connection.execute(CREATE_TABLE)
    return connection


def save_result(result: dict) -> int:
    with closing(connect()) as connection:
        cursor = connection.execute(
            "INSERT INTO snippets (language, code, result) VALUES (?, ?, ?)",
            (result["language"], result["code"], json.dumps(result)),
        )
        connection.commit()
        return cursor.lastrowid


def get_result(snippet_id: int) -> dict | None:
    with closing(connect()) as connection:
        row = connection.execute(
            "SELECT result FROM snippets WHERE id = ?", (snippet_id,)
        ).fetchone()
    return json.loads(row["result"]) if row else None


def list_recent() -> list[dict]:
    with closing(connect()) as connection:
        rows = connection.execute(
            """
            SELECT id, language, substr(trim(code), 1, 60) AS preview
            FROM snippets
            ORDER BY id DESC
            LIMIT 20
            """
        ).fetchall()
    return [dict(row) for row in rows]
