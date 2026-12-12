"""Database connection helpers for Database Detective."""

import os
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()


def get_connection_string() -> str:
    """Build a PostgreSQL connection string from environment variables."""
    url = os.getenv("DATABASE_URL")
    if url:
        return url

    host = os.getenv("PGHOST", "localhost")
    port = os.getenv("PGPORT", "5432")
    user = os.getenv("PGUSER", "postgres")
    password = os.getenv("PGPASSWORD", "")
    dbname = os.getenv("PGDATABASE", "postgres")
    return f"postgresql://{user}:{password}@{host}:{port}/{dbname}"


@contextmanager
def get_connection():
    """Open a read-only PostgreSQL connection.

    The connection is opened with default_transaction_read_only=on so that even
    if a query slips past validation it cannot modify data.
    """
    conn = psycopg.connect(
        get_connection_string(),
        row_factory=dict_row,
        autocommit=False,
        options="-c default_transaction_read_only=on",
    )
    try:
        yield conn
        conn.rollback()
    finally:
        conn.close()


def run_query(sql: str, params: tuple | None = None) -> list[dict]:
    """Run a single read-only query and return rows as dictionaries."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            if cur.description is None:
                return []
            return [dict(row) for row in cur.fetchall()]
