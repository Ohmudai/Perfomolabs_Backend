from fastapi.testclient import TestClient

from api_layer.app import app


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/voice/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"


def test_text_query_endpoint() -> None:
    response = client.post(
        "/voice/query",
        json={"query_text": "show roll allocation for cut order C102", "include_voice": False},
    )
    assert response.status_code == 200
    body = response.json()
    assert "intent" in body
    assert "response_text" in body
    assert "summary" in body
    assert body["voice_response"]["available"] is False
