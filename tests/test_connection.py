from unittest.mock import patch

import pytest

from src.connection import get_connection


@patch("src.connection.psycopg.connect")
def test_create_connection(mock_connect, db_credentials):
    result = get_connection()

    mock_connect.assert_called_once_with(
        dbname="totesys_test",
        user="test_user",
        password="test_password",
        host="localhost",
        port="5432",
    )

    assert result == mock_connect.return_value


def test_missing_database(db_credentials, monkeypatch):
    monkeypatch.delenv("PGDATABASE")

    with pytest.raises(RuntimeError):
        get_connection()


@patch("src.connection.psycopg.connect")
def test_database_override(mock_connect, db_credentials):
    get_connection(database="alternative_db")

    mock_connect.assert_called_once_with(
        dbname="alternative_db",
        user="test_user",
        password="test_password",
        host="localhost",
        port="5432",
    )
