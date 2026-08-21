# API Rate Limiter

A simple sliding-window rate limiter for FastAPI. This project was done to protect REST API endpoints by tracking each user's recent request timestamps and rejecting requests that exceed the configured limit.

## How it works

The limiter allows five requests per user during any rolling ten-second window:

1. Record the current request time in milliseconds.
2. Remove timestamps older than ten seconds.
3. Reject the request if five timestamps remain.
4. Otherwise, store the new timestamp and allow the request.

Users are identified by the `X-API-Key` request header. If that header is missing, the service uses the client's IP address.

## Project structure

```text
.
├── main.py
├── rate_limiter.py
├── simulate_requests.py
├── test_rate_limiter.py
└── requirements.txt
```

## Run the project

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn main:app --reload
```

In another terminal, simulate ten requests from the same user:

```bash
python simulate_requests.py
```

The first five requests should return `200`. The remaining requests should return `429 Too Many Requests`.

## Run the tests

```bash
python -m unittest -v
```

## Limitation

This project stores request history in memory, so it is intended as a simple demonstration. A production system with multiple servers would use a shared data store such as Redis.
