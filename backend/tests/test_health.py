from fastapi.testclient import TestClient

from app.api import health as health_module
from app.main import app

client = TestClient(app)


def test_health_db_ok(monkeypatch):
    monkeypatch.setattr(health_module, "check_db", lambda: True)
    assert client.get("/api/health").json() == {"status": "ok", "db": "ok"}


def test_health_db_unavailable(monkeypatch):
    monkeypatch.setattr(health_module, "check_db", lambda: False)
    assert client.get("/api/health").json() == {"status": "ok", "db": "unavailable"}
