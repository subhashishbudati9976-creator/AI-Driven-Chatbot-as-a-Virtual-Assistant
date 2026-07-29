from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy.sql import text

from app.core.config import settings
from app.db.database import get_db

router = APIRouter(prefix="/health", tags=["Health & Diagnostics"])


@router.get("", summary="Health Check Endpoint")
def health_check(db: Session = Depends(get_db)):  # noqa: B008
    """
    Health check endpoint returning system status, database connectivity, and timestamp.
    Used by Docker container health checks and monitoring systems.
    """
    db_status = "healthy"
    try:
        db.execute(text("SELECT 1"))
    except Exception as e:  # noqa: BLE001
        db_status = f"unhealthy: {e!s}"

    return {
        "status": "healthy" if db_status == "healthy" else "degraded",
        "app": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "database": db_status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
