from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Iterator

from app.config import settings


@contextmanager
def db() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(settings.database_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                username TEXT,
                phone TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                estimate_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS ai_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER NOT NULL,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )


def upsert_user(telegram_id: int, full_name: str, username: str | None) -> None:
    now = datetime.now().isoformat(timespec="seconds")
    with db() as conn:
        conn.execute(
            """
            INSERT INTO users (telegram_id, full_name, username, created_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(telegram_id) DO UPDATE SET
                full_name = excluded.full_name,
                username = excluded.username
            """,
            (telegram_id, full_name, username, now),
        )


def create_project(telegram_id: int, payload: dict[str, Any], estimate: dict[str, Any]) -> int:
    title = f"{payload['home_type']} • {payload['area']} m² • {payload['style']}"
    now = datetime.now().isoformat(timespec="seconds")
    with db() as conn:
        cur = conn.execute(
            """
            INSERT INTO projects (telegram_id, title, payload_json, estimate_json, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                telegram_id,
                title,
                json.dumps(payload, ensure_ascii=False),
                json.dumps(estimate, ensure_ascii=False),
                now,
            ),
        )
        return int(cur.lastrowid)


def list_projects(telegram_id: int, limit: int = 10) -> list[dict[str, Any]]:
    with db() as conn:
        rows = conn.execute(
            """
            SELECT * FROM projects
            WHERE telegram_id = ?
            ORDER BY id DESC LIMIT ?
            """,
            (telegram_id, limit),
        ).fetchall()
    return [_project_from_row(row) for row in rows]


def get_project(project_id: int, telegram_id: int | None = None) -> dict[str, Any] | None:
    query = "SELECT * FROM projects WHERE id = ?"
    params: tuple[Any, ...] = (project_id,)
    if telegram_id is not None:
        query += " AND telegram_id = ?"
        params = (project_id, telegram_id)
    with db() as conn:
        row = conn.execute(query, params).fetchone()
    return _project_from_row(row) if row else None


def save_ai_message(telegram_id: int, question: str, answer: str) -> None:
    with db() as conn:
        conn.execute(
            """
            INSERT INTO ai_messages (telegram_id, question, answer, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (telegram_id, question, answer, datetime.now().isoformat(timespec="seconds")),
        )


def stats() -> dict[str, int]:
    with db() as conn:
        users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        projects = conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0]
        ai_messages = conn.execute("SELECT COUNT(*) FROM ai_messages").fetchone()[0]
    return {"users": users, "projects": projects, "ai_messages": ai_messages}


def all_user_ids() -> list[int]:
    with db() as conn:
        rows = conn.execute("SELECT telegram_id FROM users").fetchall()
    return [int(row[0]) for row in rows]


def _project_from_row(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "telegram_id": row["telegram_id"],
        "title": row["title"],
        "payload": json.loads(row["payload_json"]),
        "estimate": json.loads(row["estimate_json"]),
        "created_at": row["created_at"],
    }
