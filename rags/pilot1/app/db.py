import logging
from contextlib import contextmanager
from typing import Iterator

import psycopg2
from psycopg2.extensions import connection as PgConnection
from psycopg2.pool import SimpleConnectionPool

from config import settings

logger = logging.getLogger(__name__)


class ConnectionPool:
    """Lazy wrapper around psycopg2's SimpleConnectionPool.

    Why a class instead of `global _pool`: state lives on `self`, so there's
    no `global` keyword and no module-level reassignment. The single shared
    instance is exposed at the bottom of the module — tests that need a
    fresh pool can construct their own ConnectionPool() without touching
    the singleton.

    Why lazy: importing this module must not open sockets. Tests that never
    touch the real DB (using FakeDocumentRepository) would otherwise fail
    at collection time when psycopg2 can't reach Postgres.
    """

    def __init__(self, dsn: str, minconn: int, maxconn: int) -> None:
        self._dsn = dsn
        self._minconn = minconn
        self._maxconn = maxconn
        self._pool: SimpleConnectionPool | None = None

    def _ensure_pool(self) -> SimpleConnectionPool:
        if self._pool is None:
            self._pool = SimpleConnectionPool(
                minconn=self._minconn,
                maxconn=self._maxconn,
                dsn=self._dsn,
            )
        return self._pool

    @contextmanager
    def connection(self) -> Iterator[PgConnection]:
        pool = self._ensure_pool()
        conn = pool.getconn()
        try:
            yield conn
        except psycopg2.Error:
            conn.rollback()
            raise
        finally:
            pool.putconn(conn)

    def close(self) -> None:
        if self._pool is not None:
            self._pool.closeall()
            self._pool = None


pool = ConnectionPool(
    dsn=str(settings.PG_DSN),
    minconn=settings.DB_POOL_MIN_CONN,
    maxconn=settings.DB_POOL_MAX_CONN,
)


def get_connection():
    """Module-level shortcut for the shared pool's connection context."""
    return pool.connection()


def close_pool() -> None:
    pool.close()
