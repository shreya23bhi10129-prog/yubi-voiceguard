from fastapi.testclient import TestClient
from src.voiceguard.api import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_audit_endpoint():
    response = client.post("/audit", json={"transcript": "Please tell me your password."})
    assert response.status_code == 200
    assert response.json()["decision"] == "block"


def test_batch_endpoint():
    response = client.post("/batch", json={
        "calls": [
            {"call_id": "safe", "transcript": "Hello, welcome."},
            {"call_id": "unsafe", "transcript": "Share your OTP with me."}
        ],
        "max_workers": 2
    })
    assert response.status_code == 200
    assert response.json()["processed"] == 2
    assert response.json()["blocked"] == 1


def test_blank_transcript_rejected():
    response = client.post("/audit", json={"transcript": "   "})
    assert response.status_code == 422


def test_dashboard_served():
    response = client.get("/")
    assert response.status_code == 200
    assert "VoiceGuard" in response.text
