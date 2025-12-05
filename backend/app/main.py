"""
FastAPI main application entry point.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os

from app.core.config import settings
from app.core.logging_config import logger
from app.db.mongo import connect_to_mongo, close_mongo_connection, init_db, seed_dummy_data

# Import routers
from app.routes import health, auth, users, session, brain, blind, context


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    """
    # Startup
    logger.info("Starting Drishtikosh backend...")
    
    # Connect to MongoDB
    await connect_to_mongo()
    
    # Initialize database and seed data
    await init_db()
    await seed_dummy_data()
    
    # Ensure audio output directory exists
    os.makedirs(settings.audio_output_dir, exist_ok=True)
    logger.info(f"Audio output directory: {settings.audio_output_dir}")
    
    logger.info("Drishtikosh backend started successfully!")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Drishtikosh backend...")
    await close_mongo_connection()
    logger.info("Drishtikosh backend shut down.")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered learning platform backend for accessibility (ADHD, Deaf, Blind modes)",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(session.router)
app.include_router(brain.router)
app.include_router(blind.router)
app.include_router(context.router)

# Mount static files for generated images
if os.path.exists(settings.generated_images_dir):
    app.mount(
        "/generated_images",
        StaticFiles(directory=settings.generated_images_dir),
        name="generated_images"
    )
    logger.info(f"Mounted static files: /generated_images -> {settings.generated_images_dir}")

# Mount static files for audio outputs
if os.path.exists(settings.audio_output_dir):
    app.mount("/audio", StaticFiles(directory=settings.audio_output_dir), name="audio")

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "docs": "/docs",
        "message": "Welcome to Drishtikosh - AI Learning for All"
    }


# App init package marker
__all__ = ["app"]
