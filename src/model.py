"""Hugging Face model loading and inference helpers."""

from .config import MAX_NEW_TOKENS, MODEL_NAME  # noqa: F401

_model = None
_tokenizer = None


def _load_hugging_face_components():
    """Load the configured Hugging Face model and tokenizer."""
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)
    return model, tokenizer


def load_model():
    """Load the tokenizer and model once for application lifetime."""
    global _model, _tokenizer

    if _model is None or _tokenizer is None:
        _model, _tokenizer = _load_hugging_face_components()

    return _model


def predict(text: str) -> str:
    """Generate a response for input text."""
    if _model is None or _tokenizer is None:
        load_model()

    inputs = _tokenizer(text, return_tensors="pt")
    generated_tokens = _model.generate(
        **inputs,
        max_new_tokens=MAX_NEW_TOKENS,
    )
    return _tokenizer.decode(
        generated_tokens[0],
        skip_special_tokens=True,
    )
