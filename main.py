import logging
from math import ceil

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from rate_limiter import SlidingWindowRateLimiter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Sliding-Window API Rate Limiter", version="1.0.0")
rate_limiter = SlidingWindowRateLimiter(max_requests=5, window_seconds=10)


def client_key(request: Request) -> str:
    """Use an API key when supplied; otherwise fall back to the client IP."""
    return request.headers.get("X-API-Key") or (request.client.host if request.client else "unknown")


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    key = client_key(request)
    result = rate_limiter.check(key)
    headers = {
        "X-RateLimit-Limit": str(result.limit),
        "X-RateLimit-Remaining": str(result.remaining),
    }
    if not result.allowed:
        headers["Retry-After"] = str(max(1, ceil(result.retry_after)))
        logger.info("Rate limit exceeded for client %s", key)
        return JSONResponse(status_code=429, content={"detail": "Too Many Requests"}, headers=headers)
    response = await call_next(request)
    response.headers.update(headers)
    return response


@app.get("/test")
async def test_endpoint():
    return {"message": "Request successful!"}
