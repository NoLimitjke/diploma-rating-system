"""System API routes."""
from fastapi import APIRouter
from datetime import datetime

router = APIRouter(tags=["system"])


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "dean-office-red-diploma",
    }


@router.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "University Dean Office - Red Diploma Service",
        "version": "1.0.0",
        "docs": "/docs",
    }