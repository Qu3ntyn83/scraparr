"""Start der Anwendung, Oberfläche, Schutz der Webhooks und Überspringen von Samples."""
import pytest
from fastapi.testclient import TestClient

from app import main, parser


@pytest.fixture(scope="module")
def client():
    with TestClient(main.app) as c:
        yield c


def test_start(client):
    assert client.get("/").status_code == 200
    status = client.get("/api/status").json()
    assert status["version"] == main.VERSION
    assert status["api_key"] is False


@pytest.mark.parametrize("dienst", ["radarr", "sonarr"])
def test_webhook_ohne_token_abgelehnt(client, dienst):
    assert client.post(f"/api/hook/{dienst}", json={"eventType": "Test"}).status_code in (401, 403)


def test_login(client, monkeypatch):
    monkeypatch.setattr(main, "WEB_USER", "admin")
    monkeypatch.setattr(main, "WEB_PASS", "test")
    assert client.get("/api/status").status_code == 401
    assert client.get("/api/status", auth=("admin", "falsch")).status_code == 401
    assert client.get("/api/status", auth=("admin", "test")).status_code == 200


def test_samples_werden_uebersprungen(client):
    assert parser.is_extra_stem("Show.S01E01.Sample.German.BDRip.XviD-GRP")
    assert not parser.is_extra_stem("Sample People (2000)")
