import asyncio
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException
from sqlalchemy.exc import ProgrammingError
from sqlalchemy.pool import NullPool

from app.core import database
from app.core.database import database_url


def test_standard_supabase_url_uses_asyncpg_and_converts_sslmode():
    url = database_url(
        "postgresql://postgres:test@db.example.invalid:5432/postgres?sslmode=require"
    )
    assert url.drivername == "postgresql+asyncpg"
    assert url.password == "test"
    assert url.query == {"ssl": "require"}


@pytest.mark.parametrize(
    "value",
    [
        "",
        "not-a-url",
        "postgresql+asyncpg://USER:PASSWORD@HOST:5432/postgres",
        "sqlite:///db.sqlite",
    ],
)
def test_invalid_database_configuration_is_a_clear_503(value):
    with pytest.raises(HTTPException) as error:
        database_url(value)
    assert error.value.status_code == 503
    assert "PASSWORD" not in error.value.detail


def test_encoded_password_and_explicit_ssl_are_preserved():
    url = database_url(
        "postgresql+asyncpg://postgres:p%40ss%23word@db.example.invalid/postgres?ssl=require"
    )
    assert url.password == "p@ss#word"
    assert url.query["ssl"] == "require"


def test_prisma_pooler_flag_is_not_forwarded_to_asyncpg():
    url = database_url(
        "postgresql://postgres:test@aws-0-example.pooler.supabase.com:6543/postgres?pgbouncer=true&sslmode=require"
    )
    assert url.query == {"ssl": "require"}


def test_transaction_pooler_avoids_statement_cache_and_name_collisions(monkeypatch):
    captured = {}

    def engine(url, **options):
        captured.update(options)
        return "test-engine"

    monkeypatch.setattr(database, "create_async_engine", engine)
    database.create_database_engine(
        "postgresql://postgres:test@aws-0-example.pooler.supabase.com:6543/postgres?pgbouncer=true"
    )
    assert captured["poolclass"] is NullPool
    args = captured["connect_args"]
    assert args["statement_cache_size"] == args["prepared_statement_cache_size"] == 0
    assert (
        args["prepared_statement_name_func"]() != args["prepared_statement_name_func"]()
    )


@pytest.mark.parametrize(
    "sqlstate,expected",
    [
        ("42703", "Faltan migraciones"),
        ("42P01", "Faltan migraciones"),
        ("08006", "No se pudo conectar"),
    ],
)
def test_database_errors_distinguish_schema_from_connection_without_secrets(
    monkeypatch, sqlstate, expected
):
    class Session:
        rollback = AsyncMock()

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return False

    session = Session()
    original = Exception("private-database-value")
    original.sqlstate = sqlstate
    error = ProgrammingError(
        "SELECT private_column", {"password": "private-password"}, original
    )
    monkeypatch.setattr(database, "session_factory", lambda: lambda: session)

    async def scenario():
        dependency = database.get_db()
        assert await anext(dependency) is session
        with pytest.raises(HTTPException) as raised:
            await dependency.athrow(error)
        assert raised.value.status_code == 503
        assert expected in raised.value.detail
        assert "private" not in raised.value.detail
        session.rollback.assert_awaited_once()

    asyncio.run(scenario())
