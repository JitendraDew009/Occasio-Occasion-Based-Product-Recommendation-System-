"""Product recommendation endpoints for Occasio."""

import logging

from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    RecommendationRequest,
    RecommendationResponse,
)
from app.services.catalog import get_catalog_service
from app.services.recommender import get_recommendation_service

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"],
)


@router.post("/", response_model=RecommendationResponse)
def get_recommendations(
    request: RecommendationRequest,
) -> RecommendationResponse:
    """Generate product recommendations for the requested occasion."""

    try:
        catalog = get_catalog_service()
        products = catalog.load_products()

        recommender = get_recommendation_service()

        recommendations = recommender.recommend(
            occasion=request.occasion,
            products=products,
            limit=request.limit,
        )

        return RecommendationResponse(
            occasion=request.occasion,
            total=len(recommendations),
            recommendations=recommendations,
        )

    except Exception as exc:
        logger.exception("Recommendation request failed.")

        raise HTTPException(
            status_code=500,
            detail="Unable to generate recommendations. Please try again.",
        ) from exc
