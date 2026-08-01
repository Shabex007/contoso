"""Small PostgreSQL access layer used throughout the project."""

from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Connection, Engine, URL

from src.config import DB_CONFIG


def get_engine() -> Engine:
    """Create a SQLAlchemy engine from the environment configuration."""
    url = URL.create(
        drivername="postgresql+psycopg2",
        username=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        database=DB_CONFIG["database"],
    )
    return create_engine(url, pool_pre_ping=True)


@contextmanager
def connect() -> Iterator[Connection]:
    """Yield a database connection and always dispose the engine afterward."""
    engine = get_engine()
    try:
        with engine.connect() as connection:
            yield connection
    finally:
        engine.dispose()


def test_connection() -> str:
    """Return the connected PostgreSQL version string."""
    with connect() as connection:
        return str(connection.execute(text("SELECT version();")).scalar_one())


def read_sql(query: str, params: dict | None = None) -> pd.DataFrame:
    """Execute a read-only SQL query and return a DataFrame."""
    with connect() as connection:
        return pd.read_sql_query(text(query), connection, params=params)
