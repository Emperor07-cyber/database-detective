"""Query performance tools."""

import json

from ..db import run_query
from ..safety import validate_readonly_query


def explain_query(sql: str, analyze: bool = False) -> dict:
    """Return the PostgreSQL execution plan for a SQL query.

    Args:
        sql: The SQL query to explain (must be read-only).
        analyze: If true, run EXPLAIN ANALYZE (executes the query).
    """
    validated = validate_readonly_query(sql)
    options = "ANALYZE, " if analyze else ""
    explain_sql = f"EXPLAIN ({options}FORMAT JSON) {validated}"
    rows = run_query(explain_sql)
    plan = rows[0].get("QUERY PLAN") if rows else None
    # psycopg returns JSON column as a Python object already.
    if isinstance(plan, str):
        try:
            plan = json.loads(plan)
        except json.JSONDecodeError:
            pass
    return {"sql": validated, "analyze": analyze, "plan": plan}


def find_slow_queries(limit: int = 10) -> list[dict]:
    """Retrieve slow-query statistics from pg_stat_statements if available.

    Args:
        limit: Maximum number of queries to return.
    """
    # Check extension availability.
    try:
        rows = run_query(
            "SELECT 1 FROM pg_extension WHERE extname = 'pg_stat_statements';"
        )
    except Exception:
        rows = []
    if not rows:
        return [
            {
                "available": False,
                "message": "pg_stat_statements extension is not installed. "
                           "Install it to enable slow-query statistics.",
            }
        ]

    try:
        return run_query(
            """
            SELECT query,
                   calls,
                   round(total_exec_time::numeric, 2) AS total_time_ms,
                   round(mean_exec_time::numeric, 2) AS mean_time_ms,
                   rows
            FROM pg_stat_statements
            ORDER BY total_exec_time DESC
            LIMIT %s;
            """,
            (limit,),
        )
    except Exception as exc:
        return [{"available": False, "message": str(exc)}]
