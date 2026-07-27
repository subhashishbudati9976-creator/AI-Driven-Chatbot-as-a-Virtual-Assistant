from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.metrics import setup_metrics
from app.db.database import init_db
from app.api import health, session, chat

# Ensure database tables are created when application starts or is imported
init_db()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan context manager handling startup & shutdown lifecycle events.
    """
    yield


# Initialize FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Backend REST API for AI-Driven Virtual Assistant Chatbot deployed with DevOps pipeline.",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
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
    """Root status endpoint redirecting to documentation or health status."""
    return {
        "message": f"Welcome to {settings.PROJECT_NAME} API",
        "version": settings.VERSION,
        "docs": "/docs",
        "health": "/api/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=True
    )
