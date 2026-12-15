from fastapi.testclient import TestClient

from src.api import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_predict_endpoint(monkeypatch):
    monkeypatch.setattr(
        "src.api.generate_response",
        lambda text: {"response": "answer", "model": "test-model"},
    )

    response = client.post("/predict", json={"text": "A service issue"})

    assert response.status_code == 200
    assert response.json() == {"response": "answer", "model": "test-model"}


def test_predict_rejects_missing_or_empty_text():
    assert client.post("/predict", json={}).status_code == 422
    assert client.post("/predict", json={"text": ""}).status_code == 422


def test_predict_maps_invalid_service_input_to_422():
    response = client.post("/predict", json={"text": "   "})

    assert response.status_code == 422


def test_metrics_endpoint(monkeypatch):
    monkeypatch.setattr(
        "src.api.get_metrics", lambda: {"request_count": 2, "average_latency": 0.1}
    )

    response = client.get("/metrics")

    assert response.status_code == 200
    assert response.json()["request_count"] == 2


def test_lifespan_loads_model_on_startup(monkeypatch):
    loaded = []
    monkeypatch.setattr("src.api.load_model", lambda: loaded.append(True))

    with TestClient(app):
        pass

    assert loaded == [True]


def test_predict_records_request_and_latency(monkeypatch):
    recorded = []
    monkeypatch.setattr("src.api.record_request", lambda: recorded.append("request"))
    monkeypatch.setattr(
        "src.api.record_latency", lambda seconds: recorded.append(seconds)
    )
    monkeypatch.setattr(
        "src.api.generate_response",
        lambda text: {"response": "answer", "model": "test-model"},
    )

    response = client.post("/predict", json={"text": "A service issue"})

    assert response.status_code == 200
    assert recorded[0] == "request"
    assert recorded[1] >= 0
