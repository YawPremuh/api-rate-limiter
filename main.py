from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from rate_limiter import RateLimiter

app = FastAPI(title="API Rate Limiter")
rate_limiter = RateLimiter(max_requests=5, window_seconds=10)

@app.middleware("http")
async def rate_limit_requests(request: Request, call_next):
    user_id = request.headers.get("X-API-Key")
    if not user_id:
        user_id = request.client.host if request.client else "unknown"

    if not rate_limiter.allow_request(user_id):
        return JSONResponse(status_code=429, content={"detail": "Too Many Requests"})

    return await call_next(request)


@app.get("/test")
async def test_endpoint():
    return {"message": "Request successful!"}
