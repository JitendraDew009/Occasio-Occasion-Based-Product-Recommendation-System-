
"""TF-IDF and keyword-based product recommendation engine for Occasio."""

import logging
import re
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import get_settings

logger = logging.getLogger(__name__)


# Each occasion has:
# - related_terms: used to expand the user's search query.
# - product_terms: product-specific signals for keyword relevance.
OCCASION_PROFILES: dict[str, dict[str, tuple[str, ...]]] = {
    "birthday": {
        "related_terms": (
            "birthday", "birthday gift", "celebration",
            "party", "surprise", "cake", "balloon",
            "personalized gift",
        ),
        "product_terms": (
            "birthday", "cake", "balloon", "celebration",
            "party", "surprise", "personalized",
        ),
    },
    "wedding": {
        "related_terms": (
            "wedding", "marriage", "bride", "groom",
            "wedding gift", "couple gift", "engagement",
            "anniversary", "celebration",
        ),
        "product_terms": (
            "wedding", "bride", "groom", "marriage",
            "couple", "engagement",
        ),
    },
    "diwali": {
        "related_terms": (
            "diwali", "deepavali", "festival of lights",
            "festive gift", "festival", "diyas",
            "decorations", "sweets", "celebration",
        ),
        "product_terms": (
            "diwali", "deepavali", "diyas", "festive",
            "festival", "lights",
        ),
    },
    "valentine's day": {
        "related_terms": (
            "valentine", "valentine's day", "love",
            "romantic gift", "couple gift", "roses",
            "chocolate", "anniversary",
        ),
        "product_terms": (
            "valentine", "love", "romantic", "couple",
            "rose", "chocolate",
        ),
    },
    "office party": {
        "related_terms": (
            "office party", "corporate event",
            "work celebration", "team celebration",
            "colleague gift", "corporate gift",
            "office", "professional",
        ),
        "product_terms": (
            "office", "corporate", "colleague",
            "professional", "team",
        ),
    },
    "anniversary": {
        "related_terms": (
            "anniversary", "relationship", "couple",
            "romantic gift", "love", "celebration",
            "personalized gift",
        ),
        "product_terms": (
            "anniversary", "couple", "romantic",
            "love", "relationship", "personalized",
        ),
    },
    "housewarming": {
        "related_terms": (
            "housewarming", "new home", "home gift",
            "home decor", "interior decoration",
            "kitchen", "home accessories",
        ),
        "product_terms": (
            "housewarming", "home", "decor",
            "decoration", "kitchen", "interior",
        ),
    },
    "christmas": {
        "related_terms": (
            "christmas", "xmas", "holiday gift",
            "festive gift", "winter celebration",
            "christmas decoration", "santa",
        ),
        "product_terms": (
            "christmas", "xmas", "holiday",
            "festive", "santa", "winter",
        ),
    },
    "mother's day": {
        "related_terms": (
            "mother's day", "mom", "mother",
            "thank you gift", "appreciation",
            "flowers", "personalized gift",
        ),
        "product_terms": (
            "mother", "mom", "appreciation",
            "personalized", "flower",
        ),
    },
    "father's day": {
        "related_terms": (
            "father's day", "dad", "father",
            "thank you gift", "appreciation",
            "personalized gift", "accessories",
        ),
        "product_terms": (
            "father", "dad", "appreciation",
            "personalized", "accessories",
        ),
    },
    "raksha bandhan": {
        "related_terms": (
            "raksha bandhan", "rakhi", "brother",
            "sister", "sibling gift", "festival",
            "traditional gift",
        ),
        "product_terms": (
            "rakhi", "raksha bandhan", "brother",
            "sister", "sibling",
        ),
    },
    "graduation": {
        "related_terms": (
            "graduation", "graduate", "achievement",
            "success", "congratulations", "celebration",
            "graduation gift",
        ),
        "product_terms": (
            "graduation", "graduate", "achievement",
            "success", "congratulations",
        ),
    },
    "baby shower": {
        "related_terms": (
            "baby shower", "new baby", "baby gift",
            "newborn", "parenthood", "celebration",
            "baby accessories",
        ),
        "product_terms": (
            "baby shower", "newborn", "baby",
            "parenthood",
        ),
    },
    "eid": {
        "related_terms": (
            "eid", "eid al-fitr", "eid al-adha",
            "festival", "festive gift", "celebration",
            "sweets", "traditional gift",
        ),
        "product_terms": (
            "eid", "festive", "festival",
            "celebration", "traditional",
        ),
    },
}


def _normalize_text(value: str) -> str:
    """Normalize text for consistent occasion matching."""
    return re.sub(r"\s+", " ", value.strip().lower())


def _contains_term(text: str, term: str) -> bool:
    """Check for a whole-word or whole-phrase match."""
    pattern = rf"(?<!\w){re.escape(term.lower())}(?!\w)"
    return re.search(pattern, text) is not None


def _get_occasion_profile(
    occasion: str,
) -> dict[str, tuple[str, ...]]:
    """Find the closest curated occasion profile, if one exists."""
    normalized_occasion = _normalize_text(occasion)

    if normalized_occasion in OCCASION_PROFILES:
        return OCCASION_PROFILES[normalized_occasion]

    return {
        "related_terms": (normalized_occasion,),
        "product_terms": (normalized_occasion,),
    }


class RecommendationService:
    """Rank eligible products using TF-IDF and curated keyword signals."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.vectorizer: TfidfVectorizer | None = None
        self.product_matrix = None
        self.indexed_products: list[dict[str, Any]] = []
        self.index_signature: tuple[tuple[str, str], ...] | None = None

    def _ensure_index(
        self,
        products: list[dict[str, Any]],
    ) -> None:
        """Build the TF-IDF product index only when the catalog changes."""
        signature = tuple(
            (
                str(product.get("product_id", "")),
                str(product.get("searchable_text", "")),
            )
            for product in products
        )

        if signature == self.index_signature:
            return

        if not products:
            self.vectorizer = None
            self.product_matrix = None
            self.indexed_products = []
            self.index_signature = signature
            return

        documents = [
            str(product.get("searchable_text", ""))
            for product in products
        ]

        vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
        )

        try:
            product_matrix = vectorizer.fit_transform(documents)
        except ValueError:
            # This can happen if every product document is empty.
            logger.warning(
                "Unable to build TF-IDF index: catalog has no usable text."
            )
            self.vectorizer = None
            self.product_matrix = None
            self.indexed_products = products.copy()
            self.index_signature = signature
            return

        self.vectorizer = vectorizer
        self.product_matrix = product_matrix
        self.indexed_products = products.copy()
        self.index_signature = signature

        logger.info(
            "TF-IDF index built for %d products with %d features.",
            len(products),
            len(vectorizer.get_feature_names_out()),
        )

    @staticmethod
    def _calculate_keyword_score(
        product_text: str,
        product_terms: tuple[str, ...],
    ) -> tuple[float, list[str]]:
        """Calculate keyword coverage and return the matched terms."""
        matched_terms = [
            term
            for term in product_terms
            if _contains_term(product_text, term)
        ]

        if not matched_terms:
            return 0.0, []

        # One matched term gives partial credit; two or more give full credit.
        keyword_score = min(len(matched_terms) / 2, 1.0)

        return keyword_score, matched_terms

    def recommend(
        self,
        occasion: str,
        products: list[dict[str, Any]],
        limit: int | None = None,
    ) -> list[dict[str, Any]]:
        """Return products ranked by their relevance to an occasion."""
        cleaned_occasion = _normalize_text(occasion)

        if not cleaned_occasion or not products:
            return []

        result_limit = (
            limit
            if limit is not None
            else self.settings.recommendation_limit
        )

        result_limit = max(1, min(result_limit, 50))

        profile = _get_occasion_profile(cleaned_occasion)

        expanded_query = " ".join(
            (cleaned_occasion, *profile["related_terms"])
        )

        self._ensure_index(products)

        if self.vectorizer is None or self.product_matrix is None:
            return []

        query_vector = self.vectorizer.transform([expanded_query])

        similarities = cosine_similarity(
            query_vector,
            self.product_matrix,
        ).flatten()

        ranked_products: list[dict[str, Any]] = []

        for index, product in enumerate(self.indexed_products):
            product_text = _normalize_text(
                str(product.get("searchable_text", ""))
            )

            keyword_score, matched_terms = (
                self._calculate_keyword_score(
                    product_text,
                    profile["product_terms"],
                )
            )

            similarity_score = float(similarities[index])

            # The combined score is a relevance ranking signal, not a probability.
            final_score = (
                0.75 * similarity_score
                + 0.25 * keyword_score
            )

            if final_score < self.settings.min_relevance_score:
                continue

            ranked_products.append(
                {
                    "product_id": product["product_id"],
                    "title": product["title"],
                    "category": product["category"],
                    "description": product["description"],
                    "image_url": product.get("image_url"),
                    "score": round(final_score, 4),
                }
            )

            logger.debug(
                "Product '%s': similarity=%.4f, keyword=%.4f, "
                "final=%.4f, matched_terms=%s",
                product["title"],
                similarity_score,
                keyword_score,
                final_score,
                matched_terms,
            )

        ranked_products.sort(
            key=lambda item: (
                item["score"],
                item["title"].lower(),
            ),
            reverse=True,
        )

        recommendations = ranked_products[:result_limit]

        logger.info(
            "Generated %d recommendations for occasion '%s'.",
            len(recommendations),
            cleaned_occasion,
        )

        return recommendations


def get_recommendation_service() -> RecommendationService:
    """Return a recommendation service instance."""
    return RecommendationService()
