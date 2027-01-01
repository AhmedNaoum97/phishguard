import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_predict_endpoint():
    response = client.post("/api/predict", json={"url": "https://example.com"})
    assert response.status_code == 200

    body = response.json()
    assert isinstance(body["is_phishing"], bool)
    assert 0.0 <= body["confidence"] <= 1.0
    assert body["url"] == "https://example.com"


@pytest.mark.parametrize("url", [
    "", "   ", "hello", "two words.com", "ftp://example.com", "javascript:alert(1)",
    "http://", "http://[bad", "a.com/" + "x" * 2048,
])
def test_invalid_input_is_rejected(url):
    response = client.post("/api/predict", json={"url": url})
    assert response.status_code == 422


@pytest.mark.parametrize("url", ["example.com", "HTTPS://Example.com/a?b=1", "http://192.168.1.1/login"])
def test_valid_input_is_accepted(url):
    assert client.post("/api/predict", json={"url": url}).status_code == 200
