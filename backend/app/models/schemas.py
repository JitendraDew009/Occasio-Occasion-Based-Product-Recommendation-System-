"""Pydantic schemas for Occasio API requests and responses."""

from pydantic import BaseModel, ConfigDict, Field, field_validator


class RecommendationRequest(BaseModel):
    """Validate incoming product recommendation requests."""

    model_config = ConfigDict(extra="forbid")

    occasion: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Occasion for which products are requested.",
        examples=["Wedding", "Birthday", "Diwali"],
    )

    limit: int = Field(
        default=10,
        ge=1,
        le=50,
        description="Maximum number of recommendations to return.",
    )

    @field_validator("occasion")
    @classmethod
    def validate_occasion(cls, value: str) -> str:
        """Remove surrounding whitespace and reject blank occasions."""

        cleaned_value = value.strip()

        if not cleaned_value:
            raise ValueError("Occasion cannot be empty or whitespace.")

        return cleaned_value


class ProductRecommendation(BaseModel):
    """Represent a single recommended product."""

    model_config = ConfigDict(extra="forbid")

    product_id: str
    title: str
    category: str
    description: str
    image_url: str | None = None
    score: float = Field(ge=0.0, le=1.0)


class RecommendationResponse(BaseModel):
    """Represent the complete recommendation API response."""

    occasion: str
    total: int = Field(ge=0)
    recommendations: list[ProductRecommendation]


class OccasionResponse(BaseModel):
    """Represent available occasion suggestions."""

    occasions: list[str]
