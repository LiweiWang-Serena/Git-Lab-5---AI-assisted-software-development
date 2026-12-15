"""Application service layer for inference requests."""

from .config import get_config
from .model import predict  # noqa: F401


def generate_response(text: str) -> dict:
    """Validate input, run inference, and return a stable response."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if not text.strip():
        raise ValueError("text must not be empty")

    config = get_config()
    if len(text) > config["max_input_length"]:
        raise ValueError(
            f"text exceeds maximum length of {config['max_input_length']} characters"
        )

    return {
        "response": predict(text),
        "model": config["model_name"],
    }
