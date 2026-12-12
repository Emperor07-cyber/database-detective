"""SQL safety helpers for Database Detective."""

import re

# Statements that must never run through the server.
DANGEROUS_KEYWORDS = {
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE", "CREATE",
    "GRANT", "REVOKE", "COPY", "VACUUM", "REINDEX", "CLUSTER", "REFRESH",
    "LOCK", "SET", "RESET", "DO", "CALL", "MERGE",
}

# Allowed leading statements for user-supplied queries.
ALLOWED_LEADING = {"SELECT", "WITH", "VALUES", "EXPLAIN", "TABLE"}


class UnsafeQueryError(ValueError):
    """Raised when a query fails safety validation."""


def _strip_comments(sql: str) -> str:
    # Remove /* */ block comments.
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.DOTALL)
    # Remove -- line comments.
    sql = re.sub(r"--[^\n]*", " ", sql)
    return sql


def validate_readonly_query(sql: str) -> str:
    """Validate that sql is a single read-only statement.

    Returns the cleaned SQL string.
    """
    if not sql or not sql.strip():
        raise UnsafeQueryError("Query must not be empty.")

    cleaned = _strip_comments(sql).strip()

    # Reject multiple statements.
    # Allow a single trailing semicolon.
    body = cleaned.rstrip()
    if body.endswith(";"):
        body = body[:-1].rstrip()
    if ";" in body:
        raise UnsafeQueryError("Multiple statements are not allowed.")

    # Leading keyword.
    first_token_match = re.match(r"^\s*([A-Za-z]+)", body)
    if not first_token_match:
        raise UnsafeQueryError("Could not determine statement type.")
    leading = first_token_match.group(1).upper()
    if leading not in ALLOWED_LEADING:
        raise UnsafeQueryError(
            f"Only read-only statements are allowed (got '{leading}')."
        )

    # Block dangerous keywords anywhere.
    tokens = re.findall(r"[A-Za-z_]+", body.upper())
    for token in tokens:
        if token in DANGEROUS_KEYWORDS:
            raise UnsafeQueryError(f"Dangerous keyword '{token}' is not allowed.")

    return body
