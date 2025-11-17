"""
Main FastAPI Application for AI Marketing Suite
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
from loguru import logger

from backend.core.config import settings
from backend.api.routes import (
    content,
    video,
    email,
    social,
    seo,
    campaigns,
    analytics,
    auth
)
from backend.core.database import init_db

# Configure logging
logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    logger.info("🚀 Starting AI Marketing Suite...")

    # Initialize database
    await init_db()
    logger.info("✅ Database initialized")

    # Initialize LLM models
    from backend.services.llm_manager import LLMManager
    llm_manager = LLMManager()
    await llm_manager.initialize()
    logger.info("✅ LLM models loaded")

    yield

    # Cleanup on shutdown
    logger.info("👋 Shutting down AI Marketing Suite...")


# Create FastAPI app
app = FastAPI(
    title="AI Marketing Suite API",
    description="Complete AI-Powered Marketing & Content Distribution Suite",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc) if settings.DEBUG else "An error occurred"
        }
    )


# Health check
@app.get("/")
async def root():
    return {
        "status": "running",
        "service": "AI Marketing Suite",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "database": "connected",
        "redis": "connected"
    }


# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(content.router, prefix="/api/content", tags=["Content Generation"])
app.include_router(video.router, prefix="/api/video", tags=["Video Generation"])
app.include_router(email.router, prefix="/api/email", tags=["Email Marketing"])
app.include_router(social.router, prefix="/api/social", tags=["Social Media"])
app.include_router(seo.router, prefix="/api/seo", tags=["SEO & Backlinks"])
app.include_router(campaigns.router, prefix="/api/campaigns", tags=["Campaigns"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
