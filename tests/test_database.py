
#!/usr/bin/env python3

from sqlalchemy import text
from conftest import test_engine


def test_connection():
    with test_engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        value = result.scalar()

        assert value == 1
