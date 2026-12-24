# ---------------- IMPORTS ----------------
from unittest.mock import patch

import psycopg
import pytest

from src.load.connection import get_connection


# ---------------- SUCCESSFUL CONNECTION ----------------
@patch("src.load.connection.psycopg.connect")
def test_create_warehouse_connection(mock_connect, warehouse_db_credentials):
    """Verify Psycopg connects using the correct warehouse credentials."""
    result = get_connection()

    mock_connect.assert_called_once_with(
        dbname="warehouse_test",
        user="warehouse_test_user",
        password="warehouse_test_password",
        host="localhost",
        port="5432",
        connect_timeout=5,
    )

    assert result is mock_connect.return_value


# ---------------- ERROR HANDLING ----------------
def test_missing_database(warehouse_db_credentials, monkeypatch):
    """Verify a RuntimeError is raised when the warehouse database name is missing."""
    monkeypatch.delenv("W_PGDATABASE")

    with pytest.raises(RuntimeError):
        get_connection()


@patch("src.load.connection.psycopg.connect")
def test_connection_failure(mock_connect, warehouse_db_credentials):
    """Verify that database connection failures are propagated."""

    mock_connect.side_effect = psycopg.OperationalError(
        "Connection refused"
    )  # Simulate a database connection failure

    with pytest.raises(psycopg.OperationalError, match="Connection refused"):
        get_connection()

    # Verify that a connection was attempted exactly once
    mock_connect.assert_called_once()
