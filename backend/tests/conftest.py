import os

from dotenv import dotenv_values

# Point the app at the TEST database BEFORE the app is imported.
# (Settings reads environment variables first, then .env.)
_base_url = os.environ.get("DATABASE_URL") or dotenv_values(".env")["DATABASE_URL"]
TEST_URL = _base_url.rsplit("/", 1)[0] + "/quizbook_test"
assert TEST_URL.endswith("_test"), "Refusing to run tests on a non-test database"
os.environ["DATABASE_URL"] = TEST_URL
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-not-for-production")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app.database.session import engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Base  # noqa: E402
from app.security.rate_limit import login_ip_limiter, login_pair_limiter  # noqa: E402

@pytest.fixture(scope="session", autouse=True)
def _schema():
    """Build a fresh schema once per test run."""
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield


@pytest.fixture(autouse=True)
def _clean_tables():
    """Empty every table after each test so tests don't affect each other."""
    yield
    login_pair_limiter.clear()
    login_ip_limiter.clear()
    names = ", ".join(t.name for t in Base.metadata.sorted_tables)
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE {names} RESTART IDENTITY CASCADE"))


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def make_teacher(client):
    """Returns a function: make_teacher('a@example.com') -> auth headers."""

    def _make(email: str, password: str = "password123") -> dict:
        client.post("/auth/register", json={"email": email, "password": password})
        r = client.post("/auth/login", data={"username": email, "password": password})
        return {"Authorization": f"Bearer {r.json()['access_token']}"}

    return _make