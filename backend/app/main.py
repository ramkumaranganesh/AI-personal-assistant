"""
Main FastAPI application.
Configures the API with routers, middleware, and CORS.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.v1 import auth, tasks, websocket, ai
from app.services.scheduler import start_scheduler, stop_scheduler

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.API_VERSION,
    debug=settings.DEBUG,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring."""
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": settings.API_VERSION,
        "environment": settings.APP_ENV,
    }


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Welcome to AI Personal Assistant API",
        "version": settings.API_VERSION,
        "docs": "/docs" if settings.DEBUG else "Documentation disabled in production",
    }


# Include routers
app.include_router(auth.router, prefix=f"/api/{settings.API_VERSION}")
app.include_router(tasks.router, prefix=f"/api/{settings.API_VERSION}")
app.include_router(ai.router, prefix=f"/api/{settings.API_VERSION}")
app.include_router(websocket.router)


# Startup event
@app.on_event("startup")
async def startup_event():
    """Execute on application startup."""
    print(f"🚀 {settings.APP_NAME} starting up...")
    print(f"📍 Environment: {settings.APP_ENV}")
    print(f"🔗 API Version: {settings.API_VERSION}")
    print(f"🤖 AI Provider: {settings.AI_PROVIDER}")

    # Start task reminder scheduler
    start_scheduler()


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Execute on application shutdown."""
    print(f"👋 {settings.APP_NAME} shutting down...")

    # Stop task reminder scheduler
    stop_scheduler()
