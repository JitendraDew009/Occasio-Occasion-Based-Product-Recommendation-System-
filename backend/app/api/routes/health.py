"""Health check endpoint for the Occasio API."""

from fastapi import APIRouter

router = APIRouter(
    tags=["Health"],
)


@router.get("/health")
def health_check() -> dict[str, str]:
    """Return the current API health status."""
    return {
        "status": "healthy",
        "service": "Occasio API",
    }
