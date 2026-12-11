"""Supported occasion endpoints for Occasio."""

from fastapi import APIRouter

router = APIRouter(
    prefix="/occasions",
    tags=["Occasions"],
)

SUPPORTED_OCCASIONS = [
    "Birthday",
    "Wedding",
    "Diwali",
    "Valentine's Day",
    "Office Party",
    "Anniversary",
    "Housewarming",
    "Christmas",
    "Mother's Day",
    "Father's Day",
    "Raksha Bandhan",
    "Graduation",
    "Baby Shower",
    "Eid",
    "Holi",
]


@router.get("/")
def get_occasions() -> dict[str, list[str]]:
    """Return the occasions supported by the recommendation engine."""
    return {
        "occasions": SUPPORTED_OCCASIONS,
    }
