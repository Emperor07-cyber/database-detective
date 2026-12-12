"""Relationship inspection tools."""

from ..db import run_query


def inspect_foreign_keys(schema: str = "public", table_name: str | None = None) -> list[dict]:
    """Inspect foreign-key relationships in a schema.

    Args:
        schema: PostgreSQL schema name (default: public).
        table_name: Optional table to filter on (either side).
    """
    sql = """
        SELECT tc.table_schema AS schema,
               tc.table_name AS table_name,
               kcu.column_name AS column_name,
               ccu.table_schema AS foreign_schema,
               ccu.table_name AS foreign_table,
               ccu.column_name AS foreign_column,
               tc.constraint_name
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
          ON tc.constraint_name = kcu.constraint_name
         AND tc.table_schema = kcu.table_schema
        JOIN information_schema.constraint_column_usage ccu
          ON ccu.constraint_name = tc.constraint_name
         AND ccu.table_schema = tc.table_schema
        WHERE tc.constraint_type = 'FOREIGN KEY'
          AND tc.table_schema = %s
    """
    params: tuple = (schema,)
    if table_name:
        sql += " AND (tc.table_name = %s OR ccu.table_name = %s)"
        params = (schema, table_name, table_name)
    sql += " ORDER BY tc.table_name, kcu.column_name;"
    return run_query(sql, params)
