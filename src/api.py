"""FastAPI application for the LLM inference service."""

import logging
from contextlib import asynccontextmanager
from time import perf_counter

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .metrics import get_metrics, record_latency, record_request
from .model import load_model
from .service import generate_response

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app):
    load_model()
    yield


app = FastAPI(title="LLMOps Assignment 3", lifespan=lifespan)


class PredictRequest(BaseModel):
    """Request body for model inference."""

    text: str = Field(..., min_length=1)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict_endpoint(request: PredictRequest):
    record_request()
    started_at = perf_counter()
    try:
        return generate_response(request.text)
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (RuntimeError, OSError) as exc:
        logger.exception("Inference failed")
        raise HTTPException(status_code=500, detail="Inference failed") from exc
    finally:
        record_latency(perf_counter() - started_at)


@app.get("/metrics")
def metrics():
    return get_metrics()
