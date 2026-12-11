"""Main application entry point for Occasio."""

from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import health, occasions, recommendations
from app.core.config import get_settings

from app.core.logging import configure_logging
from app.services.catalog import get_catalog_service
from app.services.recommender import get_recommendation_service

settings = get_settings()

configure_logging()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Initialize application services during startup."""

    catalog = get_catalog_service()
    products = catalog.load_products()

    recommender = get_recommendation_service()

    if products:
        recommender._ensure_index(products)

    yield


app = FastAPI(
    title=settings.app_name,
    description="Occasion-based product recommendation API.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    health.router,
    prefix=settings.api_v1_prefix,
)

app.include_router(
    occasions.router,
    prefix=settings.api_v1_prefix,
)

app.include_router(
    recommendations.router,
    prefix=settings.api_v1_prefix,
)


@app.get("/")
def root() -> dict[str, str]:
    """Return basic API information."""

    return {
        "message": "Welcome to Occasio API",
        "docs": "/docs",
        "health": f"{settings.api_v1_prefix}/health",
    }
