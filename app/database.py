from __future__ import annotations

from pathlib import Path
from typing import Any

import aiosqlite

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "bot.db"

_CREATE_USERS = """
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    generations_left INTEGER NOT NULL DEFAULT 2,
    is_premium INTEGER NOT NULL DEFAULT 0
)
"""


async def init_db(db_path: Path | None = None) -> None:
    path = db_path or DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    async with aiosqlite.connect(path) as db:
        await db.execute(_CREATE_USERS)
        await db.commit()


async def add_user(
    user_id: int,
    username: str | None = None,
    *,
    db_path: Path | None = None,
) -> None:
    path = db_path or DB_PATH
    async with aiosqlite.connect(path) as db:
        await db.execute(
            """
            INSERT INTO users (user_id, username)
            VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET username = excluded.username
            """,
            (user_id, username),
        )
        await db.commit()


async def get_user(
    user_id: int,
    *,
    db_path: Path | None = None,
) -> dict[str, Any] | None:
    path = db_path or DB_PATH
    async with aiosqlite.connect(path) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT user_id, username, generations_left, is_premium FROM users WHERE user_id = ?",
            (user_id,),
        ) as cursor:
            row = await cursor.fetchone()
    if row is None:
        return None
    return {
        "user_id": row["user_id"],
        "username": row["username"],
        "generations_left": row["generations_left"],
        "is_premium": bool(row["is_premium"]),
    }


async def decrement_generation(
    user_id: int,
    *,
    db_path: Path | None = None,
) -> bool:
    path = db_path or DB_PATH
    async with aiosqlite.connect(path) as db:
        cursor = await db.execute(
            """
            UPDATE users
            SET generations_left = generations_left - 1
            WHERE user_id = ? AND generations_left > 0
            """,
            (user_id,),
        )
        await db.commit()
        return cursor.rowcount > 0


async def set_premium(
    user_id: int,
    is_premium: bool,
    *,
    db_path: Path | None = None,
) -> None:
    path = db_path or DB_PATH
    async with aiosqlite.connect(path) as db:
        await db.execute(
            "UPDATE users SET is_premium = ? WHERE user_id = ?",
            (int(is_premium), user_id),
        )
        await db.commit()
