"""
FlowDesk Workflow Service - Main Application
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.db.base import init_db, dispose_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - startup and shutdown events"""
    # Startup
    print(f"🚀 Starting {settings.app_name} v{settings.app_version}")
    print(f"📊 Environment: {settings.environment}")
    print(f"🔧 Database: {settings.database_url.split('@')[1] if '@' in settings.database_url else 'configured'}")
    
    # Initialize database (optional - migrations handle this)
    # await init_db()
    
    yield
    
    # Shutdown
    print("🛑 Shutting down Workflow Service")
    await dispose_db()


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Enterprise Workflow and Approval Automation - Workflow Service",
    docs_url=f"{settings.api_prefix}/docs",
    redoc_url=f"{settings.api_prefix}/redoc",
    openapi_url=f"{settings.api_prefix}/openapi.json",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoints
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "workflow-service",
        "version": settings.app_version,
        "environment": settings.environment
    }


@app.get("/ready", tags=["Health"])
async def readiness_check():
    """Readiness check endpoint"""
    # TODO: Add database connectivity check
    return {
        "status": "ready",
        "service": "workflow-service",
        "version": settings.app_version
    }


@app.get(settings.api_prefix + "/", tags=["Root"])
async def root():
    """API root endpoint"""
    return {
        "message": "FlowDesk Workflow Service API",
        "version": settings.app_version,
        "docs_url": f"{settings.api_prefix}/docs",
        "health_url": "/health",
        "ready_url": "/ready"
    }


# Exception handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Handle 404 errors"""
    return JSONResponse(
        status_code=404,
        content={"detail": "Resource not found"}
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Handle 500 errors"""
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


# Import and include routers
# from app.api.v1.api import api_router
# app.include_router(api_router, prefix=settings.api_prefix)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
