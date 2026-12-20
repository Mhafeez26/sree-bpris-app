"""SREE-12 / SREE-21: failed-login count and lock time move from app memory into the users table."""
from sqlalchemy import inspect, text

NAME = "m001_login_lock"


def _cols(conn):
    return {c["name"] for c in inspect(conn).get_columns("users")}


def up(conn):
    cols = _cols(conn)
    if "failed_login_count" not in cols:
        conn.execute(text("ALTER TABLE users ADD COLUMN failed_login_count INTEGER NOT NULL DEFAULT 0"))
    if "locked_until" not in cols:
        conn.execute(text("ALTER TABLE users ADD COLUMN locked_until TIMESTAMP NULL"))


def down(conn):  # rollback
    cols = _cols(conn)
    if "locked_until" in cols:
        conn.execute(text("ALTER TABLE users DROP COLUMN locked_until"))
    if "failed_login_count" in cols:
        conn.execute(text("ALTER TABLE users DROP COLUMN failed_login_count"))
