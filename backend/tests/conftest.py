import os
import sys
from pathlib import Path

os.environ["JWT_SECRET"] = "test-secret-that-is-long-enough-for-hs256"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import mongomock
import pytest

import config
from app import create_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "UPLOAD_DIR", tmp_path)
    return create_app(mongomock.MongoClient().db).test_client()


@pytest.fixture
def login(client):
    """login('asha') registers and logs in that user, and returns the auth header."""

    def _login(name):
        account = {"name": name, "email": f"{name}@example.com", "password": "password123"}
        assert client.post("/api/auth/register", json=account).status_code == 201
        token = client.post("/api/auth/login", json=account).get_json()["token"]
        return {"Authorization": f"Bearer {token}"}

    return _login
