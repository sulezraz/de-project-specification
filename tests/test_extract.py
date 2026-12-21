from src.extract import extract_data
from unittest.mock import patch, MagicMock


def test_returns_none_when_no_records():
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = []

    mock_conn = MagicMock()
    mock_conn.__enter__.return_value.cursor.return_value.__enter__.return_value = mock_cursor

    with patch("src.extract.get_connection", return_value=mock_conn):
        result = extract_data("address", "2026-12-01 10:00:00")

    assert result is None


def test_returns_file_path_when_records_exist():
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [
        (1, "London"),
        (2, "Manchester")
    ]
    mock_cursor.description = [
        MagicMock(name="id"),
        MagicMock(name="city")
    ]

    mock_conn = MagicMock()
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor

    with patch("src.extract.get_connection", return_value=mock_conn):
        with patch("builtins.open", MagicMock()):
            result = extract_data("address", "2026-12-01 10:00:00")

    assert result == "/tmp/address.csv"
