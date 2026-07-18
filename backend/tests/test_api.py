from pathlib import Path

from fastapi.testclient import TestClient

from aegis.main import create_app


def test_incident_api_and_idempotency(tmp_path: Path) -> None:
    app = create_app(tmp_path / "api.db")
    with TestClient(app) as client:
        payload = {
            "service": "assistant",
            "environment": "staging",
            "responseBody": "",
            "expectedSchema": ["answer", "confidence"],
        }
        first = client.post(
            "/v1/incidents", json=payload, headers={"Idempotency-Key": "api-case"}
        )
        second = client.post(
            "/v1/incidents", json=payload, headers={"Idempotency-Key": "api-case"}
        )
        assert first.status_code == 202
        assert first.json()["state"] == "recovered"
        assert first.json()["id"] == second.json()["id"]


def test_unknown_incident_returns_404(tmp_path: Path) -> None:
    with TestClient(create_app(tmp_path / "api.db")) as client:
        assert client.get("/v1/incidents/inc_missing").status_code == 404

