import pytest


@pytest.fixture
def db_credentials(monkeypatch):
    monkeypatch.setenv("PGDATABASE", "totesys_test")
    monkeypatch.setenv("PGUSER", "test_user")
    monkeypatch.setenv("PGPASSWORD", "test_password")
    monkeypatch.setenv("PGHOST", "localhost")
    monkeypatch.setenv("PGPORT", "5432")

