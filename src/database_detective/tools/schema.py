"""Schema inspection tools."""

from ..db import run_query


def list_tables(schema: str = "public") -> list[dict]:
    """List base tables in a schema with estimated row counts.

    Args:
        schema: PostgreSQL schema name (default: public).
    """
    sql = """
        SELECT t.table_schema AS schema,
               t.table_name AS name,
               COALESCE(s.n_live_tup, 0) AS estimated_rows
        FROM information_schema.tables t
        LEFT JOIN pg_stat_user_tables s
          ON s.schemaname = t.table_schema AND s.relname = t.table_name
        WHERE t.table_schema = %s AND t.table_type = 'BASE TABLE'
        ORDER BY t.table_name;
    """
    return run_query(sql, (schema,))


def describe_table(table_name: str, schema: str = "public") -> dict:
    """Describe a table: columns, primary key, foreign keys and indexes.

    Args:
        table_name: Name of the table.
        schema: PostgreSQL schema name (default: public).
    """
    columns = run_query(
        """
        SELECT column_name, data_type, is_nullable, column_default,
               character_maximum_length, numeric_precision, numeric_scale
        FROM information_schema.columns
        WHERE table_schema = %s AND table_name = %s
        ORDER BY ordinal_position;
        """,
        (schema, table_name),
    )

    primary_key = run_query(
        """
        SELECT kcu.column_name
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
          ON tc.constraint_name = kcu.constraint_name
         AND tc.table_schema = kcu.table_schema
        WHERE tc.constraint_type = 'PRIMARY KEY'
          AND tc.table_schema = %s AND tc.table_name = %s;
        """,
        (schema, table_name),
    )

    foreign_keys = run_query(
        """
        SELECT tc.constraint_name,
               kcu.column_name AS column_name,
               ccu.table_schema AS foreign_schema,
               ccu.table_name AS foreign_table,
               ccu.column_name AS foreign_column
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
          ON tc.constraint_name = kcu.constraint_name
         AND tc.table_schema = kcu.table_schema
        JOIN information_schema.constraint_column_usage ccu
          ON ccu.constraint_name = tc.constraint_name
         AND ccu.table_schema = tc.table_schema
        WHERE tc.constraint_type = 'FOREIGN KEY'
          AND tc.table_schema = %s AND tc.table_name = %s;
        """,
        (schema, table_name),
    )

    indexes = run_query(
        """
        SELECT indexname AS name, indexdef AS definition
        FROM pg_indexes
        WHERE schemaname = %s AND tablename = %s
        ORDER BY indexname;
        """,
        (schema, table_name),
    )

    return {
        "schema": schema,
        "table": table_name,
        "columns": columns,
        "primary_key": [r["column_name"] for r in primary_key],
        "foreign_keys": foreign_keys,
        "indexes": indexes,
    }
