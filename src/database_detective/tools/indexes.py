"""Index inspection tools."""

from ..db import run_query


def inspect_indexes(table_name: str | None = None, schema: str = "public") -> list[dict]:
    """List indexes in a schema, optionally filtered by table.

    Args:
        table_name: Optional table name to filter on.
        schema: PostgreSQL schema name (default: public).
    """
    sql = """
        SELECT schemaname AS schema, tablename AS table_name,
               indexname AS name, indexdef AS definition
        FROM pg_indexes
        WHERE schemaname = %s
    """
    params: tuple = (schema,)
    if table_name:
        sql += " AND tablename = %s"
        params = (schema, table_name)
    sql += " ORDER BY tablename, indexname;"
    return run_query(sql, params)
