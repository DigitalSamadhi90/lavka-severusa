from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy import create_engine, text
from app.core.config import settings
from app.core.logger import logger

router = APIRouter()

@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check(request: Request):
    health_status = {"status": "healthy", "database": "unhealthy", "redis": "unhealthy"}
    try:
        engine = create_engine(settings.database_url)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        health_status["database"] = "healthy"
    except Exception as e:
        logger.error(f"DB Check Failed: {e}")
        health_status["status"] = "unhealthy"

    try:
        if await request.app.state.redis.ping():
            health_status["redis"] = "healthy"
    except Exception as e:
        logger.error(f"Redis Check Failed: {e}")
        health_status["status"] = "unhealthy"

    if health_status["status"] == "unhealthy":
        return JSONResponse(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, content=health_status)
    return health_status