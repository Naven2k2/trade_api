from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import Response, JSONResponse

from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.auth import verify_token
from app.rate_limiter import limiter
from app.services.data_fetcher import fetch_sector_data
from app.services.ai_analyzer import analyze_data
from app.utils.session import track_session
from app.utils.cache import get_cache, set_cache

app = FastAPI()

app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)

@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request, exc):
    return JSONResponse(
        status_code=429,
        content={"detail": "Rate limit exceeded"}
    )

@app.get("/analyze/{sector}")
@limiter.limit("5/minute")
async def analyze_sector(request: Request, sector: str, user=Depends(verify_token)):

    if not sector.isalpha():
        raise HTTPException(status_code=400, detail="Invalid sector")

    track_session(user["user"])

    cached = get_cache(sector)
    if cached:
        return Response(content=cached, media_type="text/markdown")

    raw_data = await fetch_sector_data(sector)
    report = await analyze_data(sector, raw_data)

    set_cache(sector, report)

    return Response(content=report, media_type="text/markdown")