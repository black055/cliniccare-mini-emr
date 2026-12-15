"""Shared fixtures.

Tests run against the real PostgreSQL database from the repo-root .env.
Every test runs inside one transaction that is rolled back at the end, so
nothing a test writes is kept, and existing data is never changed.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.database import engine, get_db
from app.main import app


@pytest.fixture
def db():
    connection = engine.connect()
    transaction = connection.begin()

    # "create_savepoint" turns the routers' db.commit() into a SAVEPOINT
    # release, so the outer transaction stays open and can be rolled back.
    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
        expire_on_commit=False,
    )

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db):
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


# --- Auth ------------------------------------------------------------------


# Logging in runs bcrypt, which is slow on purpose, so log in once per test run.
# Login only reads from the database, so it does not need the rollback above.
@pytest.fixture(scope="session")
def auth_headers():
    with TestClient(app) as client:
        response = client.post(
            "/auth/login", json={"username": "dr.tan", "password": "clinic123"}
        )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
