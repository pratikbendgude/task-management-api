
#!/usr/bin/env python3
import os

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

load_dotenv()

from app.database import Base, get_db
from app import models
from app.main import app


TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise ValueError(
        "TEST_DATABASE_URL is not set. "
        "Please configure it in your .env file."
    )


test_engine = create_engine(
    TEST_DATABASE_URL,
    pool_pre_ping=True,
)



@pytest.fixture(scope="session", autouse=True)
def create_test_schema():
    Base.metadata.create_all(bind=test_engine)

    # Remove data left behind by previous test runs.
    with test_engine.begin() as connection:
        connection.execute(
            text("""
                TRUNCATE TABLE
                    task_categories,
                    tasks,
                    projects,
                    categories,
                    users
                RESTART IDENTITY CASCADE
            """)
        )

    yield

    test_engine.dispose()


@pytest.fixture
def db_session(create_test_schema):
    connection = test_engine.connect()
    transaction = connection.begin()

    db = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
    )

    try:
        yield db
    finally:
        db.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()