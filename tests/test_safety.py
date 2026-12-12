import pytest

from database_detective.safety import validate_readonly_query, UnsafeQueryError


def test_allows_select():
    assert validate_readonly_query("SELECT 1") == "SELECT 1"


def test_allows_with():
    assert validate_readonly_query("WITH c AS (SELECT 1) SELECT * FROM c").startswith("WITH")


def test_blocks_delete():
    with pytest.raises(UnsafeQueryError):
        validate_readonly_query("DELETE FROM users")


def test_blocks_multiple_statements():
    with pytest.raises(UnsafeQueryError):
        validate_readonly_query("SELECT 1; DROP TABLE users;")


def test_blocks_dangerous_keyword_in_select():
    with pytest.raises(UnsafeQueryError):
        validate_readonly_query("SELECT * FROM t WHERE action = DELETE")


def test_rejects_empty():
    with pytest.raises(UnsafeQueryError):
        validate_readonly_query("   ")
