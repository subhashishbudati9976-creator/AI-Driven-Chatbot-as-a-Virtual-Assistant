from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import chat, health, session
from app.core.config import settings
from app.core.logger import get_logger, setup_logging
from app.core.metrics import setup_metrics
from app.db.database import init_db

# Initialize application logging configuration
setup_logging()
logger = get_logger(__name__)

# Ensure database schema is initialized on startup
init_db()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan context manager handling startup & shutdown lifecycle events.
    """
    logger.info(
        f"Starting {settings.PROJECT_NAME} v{settings.VERSION} [{settings.ENVIRONMENT}]"
    )
    yield
    logger.info(f"Shutting down {settings.PROJECT_NAME}")


# Initialize FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Backend REST API for AI-Driven Virtual Assistant Chatbot deployed with DevOps pipeline.",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


# Global Exception Handler for unexpected server errors
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled server exception on {request.method} {request.url.path}: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An internal server error occurred. Please check logs for details."
        },
    )


# Configure CORS Middleware for Frontend React connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instrument Prometheus Metrics Exporter (/metrics)
setup_metrics(app)

# Include API Routers under /api prefix
app.include_router(health.router, prefix="/api")
app.include_router(session.router, prefix="/api")
app.include_router(chat.router, prefix="/api")


@app.get("/", summary="Root Endpoint")
def root():
    """Root status endpoint providing API information and documentation routes."""
    return {
        "message": f"Welcome to {settings.PROJECT_NAME} API",
        "version": settings.VERSION,
        "docs": "/docs",
        "health": "/api/health",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=True,
    )
