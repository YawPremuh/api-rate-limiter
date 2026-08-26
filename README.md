# API Rate Limiter

A per-client sliding-window rate limiter integrated with FastAPI. It stores request timestamps with nanosecond precision, rejects excess traffic with HTTP `429`, and exposes rate-limit response headers.

## Features

- Sliding-window request tracking
- Independent limits by `X-API-Key`
- Client IP fallback when no API key is provided
- Thread-safe in-memory request logs
- HTTP `429 Too Many Requests` enforcement
- Deterministic unit tests with a controllable clock
- Async traffic simulation with HTTPX

## Project structure

```text
.
├── main.py                 # FastAPI service and middleware
├── rate_limiter.py         # Sliding-window implementation
├── simulate_requests.py    # Example (simulated) burst-traffic client
├── test_rate_limiter.py    # Unit tests
└── requirements.txt
```

## How It Works

Each client is identified using its `X-API-Key`. The client's IP address is used instead if no API key is supplied.

For every request, the rate limiter:

1. Records the request timestamp.
2. Removes timestamps that have fallen outside the active sliding window.
3. Checks how many valid requests remain inside the window.
4. Allows the request if the client is below the configured limit.
5. Returns HTTP `429` if the client has exceeded the limit.

Unlike a fixed-window limiter this sliding-window approach evaluates the exact rolling time period preceding each request to prevent bursts around window boundaries.

The default policy allows:

```text
5 requests per client
10-second rolling window
```

## Run Locally

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the FastAPI server:

```bash
uvicorn main:app --reload --port 8000
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive Swagger documentation is available at:

```text
http://127.0.0.1:8000/docs
```

## Example Request

```bash
curl -i \
  -H "X-API-Key: demo-user" \
  http://127.0.0.1:8000/test
```

A successful request includes rate-limit metadata:

```text
HTTP/1.1 200 OK
X-RateLimit-Limit: 5
X-RateLimit-Remaining: 4
```

After the fifth request within the rolling ten-second window, additional requests are rejected:

```text
HTTP/1.1 429 Too Many Requests
X-RateLimit-Limit: 5
X-RateLimit-Remaining: 0
Retry-After: ...
```

Once older requests expire from the sliding window, new requests are accepted automatically.

## Traffic Simulation

Run the traffic simulator in a separate terminal while the API server is running:

```bash
python simulate_requests.py
```

The simulation can be used to generate sequential or concurrent traffic and verify that the rate limiter continues enforcing quotas under burst load.

Example output:

```text
Request 001: 200 (remaining: 4)
Request 002: 200 (remaining: 3)
Request 003: 200 (remaining: 2)
Request 004: 200 (remaining: 1)
Request 005: 200 (remaining: 0)
Request 006: 429 (remaining: 0)
...
```

For concurrency testing, the simulator can launch multiple requests simultaneously using Python `asyncio` and HTTPX. This helps validate that the limiter remains correct under contention and does not allow requests beyond the configured quota.

## Load Testing

The rate limiter can be stress-tested using larger workloads, such as:

```text
5,000 total requests

Concurrency levels:
50
100
200
500
```

Useful metrics to evaluate include:

- Total requests
- Concurrent requests
- Requests accepted (`200`)
- Requests rate-limited (`429`)
- Error rate
- Throughput in requests per second
- p50 latency
- p95 latency
- p99 latency

Concurrency testing is particularly useful for detecting race conditions in which simultaneous requests could otherwise exceed the configured limit.

## Run Tests

Run the complete unit-test suite with:

```bash
python -m unittest -v
```

The tests validate sliding-window behavior, request expiration, quota enforcement, and deterministic timing behavior.

## Tech Stack

- Python
- FastAPI
- HTTPX
- asyncio
- Uvicorn
- Python `unittest`

## Rate-Limit Behavior

For the default configuration:

```text
Limit:   5 requests
Window:  10 seconds
```

A client may make up to five requests during any rolling ten-second interval. Requests beyond that limit receive an error:

```text
429 Too Many Requests
```

As timestamps expire from the sliding window, capacity becomes available again without requiring a fixed-window reset.