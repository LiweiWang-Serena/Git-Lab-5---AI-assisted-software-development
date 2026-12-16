# LLMOps Assignment 3: Deploying and Operating an LLM Service

This assignment builds on PromptOps and ModelOps by turning a lightweight Hugging Face model into a small, testable inference service.

## Objective

You will practice the operational lifecycle:

```text
Model -> Inference Application -> API -> Testing -> Container -> Health/Metrics
```

The goal is an understandable local service, not a production-scale platform. The instructor-selected model is configured as `sshleifer/tiny-gpt2` in `src/config.py`.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
make install
```

## Test-Driven Workflow

The starter repository contains real tests and incomplete functions marked `# TODO: STUDENT IMPLEMENT`. Run the tests first; they should fail meaningfully before the TODOs are completed.

```bash
make test
```

For each failure, find the related TODO, ask GitHub Copilot for help, implement and review the change, and run the tests again. Model tests use fakes so ordinary unit tests do not download or execute the Hugging Face model.

## Commands

```bash
make install
make test
make lint
make check
make run
make build
```

Run `make check` and `make build` before submitting. The Docker image can be started with:

```bash
docker run -p 8000:8000 llmops-assignment-3
```

## Local API Checks

With `make run` running in another terminal:

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"The database connection is failing."}'
curl http://localhost:8000/metrics
```

## Assignment Tasks

Complete the TODOs in configuration, model loading and inference, service validation, FastAPI endpoints, request handling, and metrics. Load the model once at application lifetime rather than once per request. Keep model logic in `src/model.py`, application behavior in `src/service.py`, and HTTP concerns in `src/api.py`.

## Operational Analysis

1. **Why should the model be loaded once rather than for every request?**

   Loading a model means reading its weights from disk or the network and moving them into memory, which can take seconds even for a small model. Doing that on every request would make each response slow and waste memory and CPU. In this service, the FastAPI `lifespan` handler calls `load_model()` once at startup, and `load_model()` caches the model and tokenizer in module-level variables, so every later request reuses them.

2. **Why is a health endpoint useful?**

   `/health` gives operators and platforms such as Kubernetes or a load balancer a cheap way to check whether the service is alive and accepting requests, so they can route traffic away from or restart a broken instance. The current endpoint only confirms that the server responds. A production version could also report whether the model has finished loading.

3. **What should happen when inference fails?**

   The failure should be contained and reported clearly, without crashing the service. Invalid input is a client error, so the API returns 422 with a specific message such as "text must not be empty." A failure inside the model is a server error, so the API logs the full exception for developers and returns 500 with a generic "Inference failed" message, without exposing internal details. Only `RuntimeError` and `OSError` are treated as inference failures; other unexpected exceptions go to FastAPI's default handler. Latency is recorded in a `finally` block, so failed requests are still measured.

4. **Why should application logic be separated from the API layer?**

   `api.py` handles HTTP concerns (routes, status codes, JSON), `service.py` handles business rules (input validation and the response format), and `model.py` handles loading and inference. Each layer can change or be tested on its own. The tests show this: API tests replace `generate_response` with a fake, service tests replace `predict` with a fake, and model tests use a fake model and tokenizer, so the whole suite runs in under a second without downloading the model.

5. **What metrics would you monitor in a real production LLM service?**

   - Request rate, and error rate split into 4xx (client errors) and 5xx (server errors), since only 5xx means the service itself is broken.
   - Latency percentiles such as p50, p95, and p99 instead of only the average, because an average can hide a small number of very slow requests.
   - LLM-specific metrics: input and output token counts, time to first token, and tokens per second, which drive cost and perceived speed.
   - Resource usage: CPU or GPU memory, queue length, and number of replicas.
   - Output quality, tracked separately through offline evaluation or sampled review, because a fast and healthy service can still give wrong answers.

6. **What limitations does this simple service have?**

   - Metrics are kept in memory, reset on every restart, and only record request count and average latency. The `+=` updates are also not thread-safe, so concurrent requests could lose counts. A production service would use a library such as Prometheus.
   - The model is downloaded when the container starts, so startup needs network access and is slow the first time.
   - The `ValueError`/`TypeError` handler cannot distinguish bad user input from an internal bug that raises the same exception types; a custom validation exception would be more precise.
   - There is no authentication or rate limiting, so anyone who can reach the port can use the model.
   - `tiny-gpt2` is a test model: the response echoes the input and then repeats one word ("stairs") until it hits the 64-token limit, and there is no check on output quality.
   - There is no request batching, so throughput is limited.

## Copilot Policy

GitHub Copilot may help with FastAPI, Pydantic, mocking, error handling, Docker, debugging, and Ruff. You remain responsible for understanding, reviewing, and testing the generated code.
