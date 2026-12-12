
#!/usr/bin/env python3

import os

import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from fastapi.testclient import TestClient

from app.database import get_db
from app.main import app


# Load environment variables from .env
load_dotenv()


# Get the test database URL
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise ValueError(
        "TEST_DATABASE_URL is not set. "
        "Please configure it in your .env file."
    )


# Create a separate engine for the test database
test_engine = create_engine(TEST_DATABASE_URL)




# Provide a database session to individual tests
@pytest.fixture
def db_session():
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


# Override FastAPI's database dependency
def override_get_db():
    db = TestSessionLocal()

    try:
        yield db
    finally:
        db.close()


# Make FastAPI use the test database
app.dependency_overrides[get_db] = override_get_db
# Whenever FastAPI asks for get_db, give it override_get_db instead.

# Provide a test client for API requests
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
