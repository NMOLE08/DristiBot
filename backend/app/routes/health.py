"""
Health check route.
"""

from fastapi import APIRouter
from datetime import datetime

router = APIRouter(tags=["Health"])


@router.get("/healthz")
async def health_check():
    """
    Health check endpoint.
    Returns the status of the service.
    """
    return {
        "status": "healthy",
        "service": "Drishtikosh Backend",
        "timestamp": datetime.utcnow().isoformat()
    }
