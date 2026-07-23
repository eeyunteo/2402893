import os
import sys

os.environ.setdefault("POSTGRES_HOST", "db")
os.environ.setdefault("POSTGRES_DB", "appdb")
os.environ.setdefault("POSTGRES_USER", "appuser")
os.environ.setdefault("POSTGRES_PASSWORD", "appdb_2402893_pw")
os.environ.setdefault("FLASK_SECRET_KEY", "test-secret-key")
os.environ.setdefault("SESSION_COOKIE_SECURE", "false")

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest

from app import app as flask_app
from db import get_connection


@pytest.fixture
def client():
    flask_app.config["TESTING"] = True
    with flask_app.test_client() as test_client:
        yield test_client


@pytest.fixture
def db_conn():
    conn = get_connection()
    yield conn
    conn.close()


@pytest.fixture(autouse=True)
def cleanup_test_users(db_conn):
    yield
    with db_conn.cursor() as cur:
        cur.execute('DELETE FROM "2402893" WHERE username LIKE %s', ("pytest_%",))
    db_conn.commit()
