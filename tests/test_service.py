import pytest

from src import service


def test_generate_response_returns_stable_structure(monkeypatch):
    monkeypatch.setattr(service, "predict", lambda text: "generated response")

    result = service.generate_response("Explain HTTP 503 errors.")

    assert result["response"] == "generated response"
    assert result["model"]


def test_generate_response_rejects_invalid_input(monkeypatch):
    monkeypatch.setattr(service, "predict", lambda text: "should not run")

    with pytest.raises(ValueError):
        service.generate_response("   ")

    with pytest.raises(TypeError):
        service.generate_response(123)


def test_generate_response_rejects_input_over_configured_limit(monkeypatch):
    monkeypatch.setattr(
        service,
        "predict",
        lambda text: pytest.fail("predict should not run for oversized input"),
    )

    too_long_text = "x" * (service.get_config()["max_input_length"] + 1)

    with pytest.raises(ValueError):
        service.generate_response(too_long_text)
