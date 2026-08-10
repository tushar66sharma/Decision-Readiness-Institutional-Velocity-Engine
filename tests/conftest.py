import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.llm.gateway import get_provider  # noqa: E402
from app.store import InMemoryStore  # noqa: E402

DATA_DIR = ROOT / "data"

PG_DSN = os.getenv(
    "TEST_DATABASE_URL",
    os.getenv("DATABASE_URL", "postgresql://think9:think9local@localhost:5433/think9"),
)


def utc(y: int, m: int, d: int) -> datetime:
    return datetime(y, m, d, tzinfo=timezone.utc)


@pytest.fixture(scope="session")
def store() -> InMemoryStore:
    return InMemoryStore(DATA_DIR)


@pytest.fixture(scope="session")
def llm():
    return get_provider("mock")


def _postgres_available() -> tuple[bool, str]:
    """Probe once. A missing driver and an unreachable database are different
    reasons to skip, and the skip message says which — a test suite that reports
    'skipped' without saying why trains people to ignore skips."""
    try:
        import psycopg  # noqa: F401
        from pgvector.psycopg import register_vector  # noqa: F401
    except ImportError as exc:
        return False, f"psycopg/pgvector not installed ({exc.name})"
    try:
        import psycopg

        with psycopg.connect(PG_DSN, connect_timeout=3) as conn:
            n = conn.execute("SELECT count(*) FROM evidence_unit").fetchone()[0]
        if n == 0:
            return False, "database reachable but not seeded — run scripts/seed_pg.py"
        return True, ""
    except Exception as exc:  # noqa: BLE001 — any connection failure is a skip
        return False, f"PostgreSQL not reachable at {PG_DSN}: {type(exc).__name__}"


PG_OK, PG_SKIP_REASON = _postgres_available()

requires_postgres = pytest.mark.skipif(not PG_OK, reason=PG_SKIP_REASON)


@pytest.fixture(scope="session")
def pg_store():
    """The Postgres-backed store, or a clean skip.

    Session-scoped because construction issues three reference-data queries and
    the tests are read-only.
    """
    if not PG_OK:
        pytest.skip(PG_SKIP_REASON)
    from app.store import PostgresStore

    return PostgresStore(PG_DSN)
