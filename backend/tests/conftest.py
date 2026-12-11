import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.pop("SURAKSHA_ADMIN_KEY", None)
os.environ["DISPATCH_MODE"] = "mock"
os.environ["EMAIL_ENABLED"] = "false"

ADMIN_KEY = "test-admin-key"


@pytest.fixture
def client():
    from fastapi.testclient import TestClient

    from app.main import app

    return TestClient(app)


@pytest.fixture
def admin_key(monkeypatch):
    monkeypatch.setenv("SURAKSHA_ADMIN_KEY", ADMIN_KEY)
    return ADMIN_KEY
