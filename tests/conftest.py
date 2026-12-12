
#!/usr/bin/env python3

import os

import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from fastapi.testclient import TestClient

# Load environment variables before importing the application
load_dotenv()

from app.database import Base, get_db
from app import models
from app.main import app


# Get the test database URL
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise ValueError(
        "TEST_DATABASE_URL is not set. "
        "Please configure it in your .env file."
    )


# Create a separate engine for the test database
test_engine = create_engine(TEST_DATABASE_URL)


# Create tables in the test database before tests start
@pytest.fixture(scope="session", autouse=True)
def create_test_schema():
    Base.metadata.create_all(bind=test_engine)
    yield
    test_engine.dispose()


# Provide a database session to individual tests
@pytest.fixture
def db_session(create_test_schema):
    connection = test_engine.connect()
    transaction = connection.begin()

    db = Session(
        bind=connection,
        join_transaction_mode="create_savepoint"
    )

    try:
        yield db
    finally:
        db.close()
        transaction.rollback()
        connection.close()


# Provide a test client for API requests
@pytest.fixture
def client(db_session):

    # Override FastAPI's database dependency
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
