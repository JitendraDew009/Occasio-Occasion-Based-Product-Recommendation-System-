"""Product catalog loading, filtering, and normalization for Occasio."""

import json
import logging
from functools import lru_cache
from typing import Any

from app.core.config import get_settings

logger = logging.getLogger(__name__)


CATEGORY_RULES: dict[str, tuple[str, ...]] = {
    "Flowers": (
        "flower", "bouquet", "rose", "tulip", "orchid",
    ),
    "Chocolates & Sweets": (
        "chocolate", "cake", "sweet", "candy", "dessert",
    ),
    "Gift Hampers": (
        "hamper", "gift box", "gift basket", "combo",
    ),
    "Jewelry & Accessories": (
        "jewelry", "jewellery", "necklace", "bracelet",
        "ring", "earring", "watch",
    ),
    "Fashion & Accessories": (
        "shirt", "dress", "clothing", "bag", "wallet",
        "scarf", "fashion",
    ),
    "Home & Decor": (
        "decor", "decoration", "lamp", "candle", "vase",
        "showpiece", "wall art",
    ),
    "Beauty & Wellness": (
        "beauty", "skin care", "skincare", "perfume",
        "fragrance", "wellness", "spa",
    ),
    "Electronics": (
        "electronic", "headphone", "earphone", "speaker",
        "gadget", "charger",
    ),
    "Toys & Games": (
        "toy", "game", "puzzle", "doll", "teddy",
    ),
    "Office & Stationery": (
        "office", "stationery", "notebook", "pen",
        "diary", "planner",
    ),
}


def _clean_text(value: Any) -> str:
    """Convert a value to clean text without exposing null-like values."""
    if value is None:
        return ""

    if isinstance(value, str):
        return value.strip()

    return str(value).strip()


def _extract_image_url(value: Any) -> str | None:
    """Extract an image URL from a string or a common image object."""
    if isinstance(value, str):
        cleaned = value.strip()
        return cleaned or None

    if isinstance(value, dict):
        for key in ("url", "src", "original", "path"):
            candidate = value.get(key)
            if isinstance(candidate, str) and candidate.strip():
                return candidate.strip()

    return None


def _infer_category(title: str, description: str, slug: str) -> str:
    """Infer a readable category from the available product text."""
    searchable_text = " ".join(
        (title, description, slug)
    ).lower()

    for category, keywords in CATEGORY_RULES.items():
        if any(keyword in searchable_text for keyword in keywords):
            return category

    return "Gifts"


def normalize_product(raw_product: dict[str, Any]) -> dict[str, Any] | None:
    """Convert one raw dataset record into Occasio's internal product format."""

    product_id = _clean_text(raw_product.get("id"))
    title = _clean_text(raw_product.get("name"))

    if not product_id or not title:
        logger.warning(
            "Skipping product because its ID or name is missing."
        )
        return None

    description = (
        _clean_text(raw_product.get("shortDescription"))
        or _clean_text(raw_product.get("description"))
        or title
    )

    slug = _clean_text(raw_product.get("slug"))

    category = _infer_category(
        title=title,
        description=description,
        slug=slug,
    )

    searchable_text = " ".join(
        part
        for part in (
            title,
            description,
            _clean_text(raw_product.get("description")),
            slug,
            _clean_text(raw_product.get("brand")),
            category,
        )
        if part
    )

    return {
        "product_id": product_id,
        "title": title,
        "category": category,
        "description": description,
        "image_url": _extract_image_url(
            raw_product.get("mainImage")
        ),
        "brand": _clean_text(raw_product.get("brand")) or None,
        "price": _clean_text(raw_product.get("price")) or None,
        "searchable_text": searchable_text,
    }


class CatalogService:
    """Load and provide eligible, normalized products."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def load_products(self) -> list[dict[str, Any]]:
        """Read the JSON dataset and return eligible normalized products."""
        dataset_path = self.settings.products_file_path

        if not dataset_path.exists():
            raise FileNotFoundError(
                f"Product dataset not found: {dataset_path}"
            )

        try:
            with dataset_path.open("r", encoding="utf-8") as file:
                raw_products = json.load(file)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Product dataset contains invalid JSON: {dataset_path}"
            ) from exc

        if not isinstance(raw_products, list):
            raise ValueError(
                "Product dataset must contain a JSON array."
            )

        eligible_products: list[dict[str, Any]] = []
        skipped_count = 0

        for raw_product in raw_products:
            if not isinstance(raw_product, dict):
                skipped_count += 1
                continue

            status = _clean_text(
                raw_product.get("status")
            ).upper()

            is_approved = raw_product.get("isApproved") is True

            if status != "ACTIVE" or not is_approved:
                skipped_count += 1
                continue

            normalized_product = normalize_product(raw_product)

            if normalized_product is None:
                skipped_count += 1
                continue

            eligible_products.append(normalized_product)

        logger.info(
            "Catalog loaded: %d eligible products, %d skipped.",
            len(eligible_products),
            skipped_count,
        )

        if not eligible_products:
            logger.warning(
                "No eligible products were found in the dataset."
            )

        return eligible_products


@lru_cache(maxsize=1)
def get_catalog_service() -> CatalogService:
    """Return a cached catalog service instance."""
    return CatalogService()
