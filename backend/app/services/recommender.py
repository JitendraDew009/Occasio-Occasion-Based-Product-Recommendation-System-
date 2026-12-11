"""Hybrid occasion-based recommendation engine for Occasio."""

import logging
import re
from functools import lru_cache
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import get_settings

logger = logging.getLogger(__name__)


# Specific terms are preferred over broad words such as "gift" or "festival".
# exact_terms provide strong signals when an occasion is explicitly mentioned.
OCCASION_PROFILES: dict[str, dict[str, tuple[str, ...]]] = {
    "birthday": {
    "related_terms": (
        "birthday", "birthday gift", "birthday cake",
        "birthday surprise", "personalized birthday present",
        "birthday present",
    ),
    "product_terms": (
        "birthday", "birthday cake", "balloon",
        "personalized", "story book", "photo frame",
        "birthday surprise",
    ),
    "exact_terms": ("birthday",),
    "excluded_terms": ("christmas", "diwali", "holi", "wedding"),
    },
    "wedding": {
        "related_terms": (
            "wedding", "marriage", "bride and groom",
            "wedding present", "couple keepsake",
            "engagement celebration",
        ),
        "product_terms": (
            "wedding", "bride", "groom", "marriage",
            "engagement", "couple", "newlyweds",
        ),
        "exact_terms": ("wedding", "marriage"),
        "excluded_terms": ("christmas", "diwali", "holi"),
    },
    "diwali": {
    "related_terms": (
        "diwali", "deepavali", "diwali hamper",
        "diwali dry fruits", "diya", "deepavali decoration",
        "diwali sweets", "dry fruits gift box",
    ),
    "product_terms": (
        "diwali", "deepavali", "diya",
        "diwali hamper", "diwali dry fruits",
        "diwali sweets", "gift box", "dry fruits",
    ),
    "exact_terms": ("diwali", "deepavali"),
    "excluded_terms": ("holi", "christmas", "eid"),
    },
    "valentine's day": {
        "related_terms": (
            "valentine's day", "valentine", "romantic present",
            "couple gift", "roses", "love keepsake",
            "chocolate for valentine",
        ),
        "product_terms": (
            "valentine", "romantic", "couple", "rose",
            "love", "chocolate", "forever rose",
        ),
        "exact_terms": ("valentine", "valentine's day"),
        "excluded_terms": ("christmas", "diwali", "holi"),
    },
    "office party": {
        "related_terms": (
            "office party", "corporate event",
            "colleague appreciation", "team celebration",
            "professional accessories", "office stationery",
        ),
        "product_terms": (
            "office", "corporate", "colleague",
            "professional", "stationery", "executive",
            "team",
        ),
        "exact_terms": ("office party", "corporate event"),
        "excluded_terms": ("wedding", "valentine", "baby shower"),
    },
    "anniversary": {
        "related_terms": (
            "anniversary", "relationship milestone",
            "couple keepsake", "romantic present",
            "personalized anniversary present",
        ),
        "product_terms": (
            "anniversary", "couple", "romantic",
            "relationship", "personalized", "love",
        ),
        "exact_terms": ("anniversary",),
        "excluded_terms": ("christmas", "diwali", "holi"),
    },
    "housewarming": {
        "related_terms": (
            "housewarming", "new home", "home decoration",
            "home accessories", "interior decor",
            "kitchen accessories",
        ),
        "product_terms": (
            "housewarming", "new home", "home decor",
            "decoration", "interior", "kitchen",
        ),
        "exact_terms": ("housewarming", "new home"),
        "excluded_terms": ("valentine", "wedding"),
    },
    "christmas": {
        "related_terms": (
            "christmas", "xmas", "christmas decoration",
            "christmas hamper", "holiday season",
            "christmas present",
        ),
        "product_terms": (
            "christmas", "xmas", "santa",
            "christmas decoration", "christmas hamper",
        ),
        "exact_terms": ("christmas", "xmas"),
        "excluded_terms": ("diwali", "holi", "eid"),
    },
    "mother's day": {
        "related_terms": (
            "mother's day", "mothers day", "mom appreciation",
            "mother appreciation", "personalized present",
            "flowers for mother",
        ),
        "product_terms": (
            "mother's day", "mothers day", "mother",
            "mom", "appreciation", "personalized",
        ),
        "exact_terms": ("mother's day", "mothers day"),
        "excluded_terms": ("father's day", "christmas"),
    },
    "father's day": {
        "related_terms": (
            "father's day", "fathers day", "dad appreciation",
            "father appreciation", "personalized present",
            "accessories for father",
        ),
        "product_terms": (
            "father's day", "fathers day", "father",
            "dad", "appreciation", "personalized",
        ),
        "exact_terms": ("father's day", "fathers day"),
        "excluded_terms": ("mother's day", "christmas"),
    },
    "raksha bandhan": {
        "related_terms": (
            "raksha bandhan", "rakhi", "sibling present",
            "brother and sister", "rakhi celebration",
        ),
        "product_terms": (
            "raksha bandhan", "rakhi", "sibling",
            "brother", "sister",
        ),
        "exact_terms": ("raksha bandhan", "rakhi"),
        "excluded_terms": ("christmas", "valentine"),
    },
    "graduation": {
        "related_terms": (
            "graduation", "graduate achievement",
            "graduation celebration", "congratulations",
            "graduation keepsake",
        ),
        "product_terms": (
            "graduation", "graduate", "achievement",
            "congratulations", "graduation keepsake",
        ),
        "exact_terms": ("graduation", "graduate"),
        "excluded_terms": ("christmas", "diwali"),
    },
    "baby shower": {
        "related_terms": (
            "baby shower", "newborn present",
            "new baby", "baby accessories",
            "parenthood celebration",
        ),
        "product_terms": (
            "baby shower", "newborn", "baby",
            "parenthood",
        ),
        "exact_terms": ("baby shower", "newborn"),
        "excluded_terms": ("wedding", "valentine"),
    },
    "eid": {
        "related_terms": (
            "eid", "eid al-fitr", "eid al-adha",
            "eid celebration", "eid sweets",
            "eid decoration",
        ),
        "product_terms": (
            "eid", "eid al-fitr", "eid al-adha",
            "ramadan", "eid sweets",
        ),
        "exact_terms": ("eid", "eid al-fitr", "eid al-adha"),
        "excluded_terms": ("christmas", "diwali", "holi"),
    },
    "holi": {
        "related_terms": (
            "holi", "festival of colors", "holi celebration",
            "holi colors", "holi decoration",
        ),
        "product_terms": (
            "holi", "festival of colors", "holi colors",
        ),
        "exact_terms": ("holi",),
        "excluded_terms": ("diwali", "christmas", "eid"),
    },
}


# Broad words do not provide useful evidence for an unknown occasion.
GENERIC_QUERY_TERMS = {
    "gift", "gifts", "present", "presents", "celebration",
    "party", "event", "special", "festival", "festive",
    "occasion", "surprise", "for", "the", "and", "a",
}


def _normalize_text(value: str) -> str:
    """Normalize text for consistent matching."""
    return re.sub(r"\s+", " ", value.strip().lower())


def _contains_term(text: str, term: str) -> bool:
    """Match a complete word or phrase, not a partial substring."""
    pattern = rf"(?<!\w){re.escape(term.lower())}(?!\w)"
    return re.search(pattern, text) is not None


def _get_occasion_profile(
    occasion: str,
) -> dict[str, tuple[str, ...]] | None:
    """Return a known occasion profile, or None for an unknown occasion."""
    return OCCASION_PROFILES.get(_normalize_text(occasion))


def _get_distinctive_query_terms(occasion: str) -> tuple[str, ...]:
    """Extract meaningful words from an unrecognized occasion."""
    words = re.findall(r"[a-z0-9]+", _normalize_text(occasion))

    return tuple(
        word for word in words
        if word not in GENERIC_QUERY_TERMS and len(word) > 1
    )


def _calculate_keyword_score(
    product_text: str,
    profile: dict[str, tuple[str, ...]],
) -> tuple[float, list[str], bool]:
    """Calculate keyword relevance and detect exact occasion mentions."""
    product_terms = profile["product_terms"]

    matched_terms = [
        term for term in product_terms
        if _contains_term(product_text, term)
    ]

    exact_match = any(
        _contains_term(product_text, term)
        for term in profile["exact_terms"]
    )

    if exact_match:
        return 1.0, matched_terms, True

    if not matched_terms:
        return 0.0, [], False

    # One specific match gives partial credit; multiple matches give more.
    keyword_score = min(len(matched_terms) / 2.0, 1.0)

    return keyword_score, matched_terms, False


def _calculate_diversity_penalty(
    candidate: dict[str, Any],
    selected: list[dict[str, Any]],
) -> float:
    """Penalize repeated categories and highly similar product titles."""
    penalty = 0.0

    candidate_category = candidate["category"]
    category_count = sum(
        item["category"] == candidate_category
        for item in selected
    )

    if category_count >= 2:
        penalty += 0.10
    elif category_count == 1:
        penalty += 0.035

    candidate_words = set(
        re.findall(r"[a-z0-9]+", candidate["title"].lower())
    )

    for item in selected:
        selected_words = set(
            re.findall(r"[a-z0-9]+", item["title"].lower())
        )

        if not candidate_words or not selected_words:
            continue

        union = candidate_words | selected_words
        overlap = candidate_words & selected_words
        title_similarity = len(overlap) / len(union)

        if title_similarity >= 0.5:
            penalty += 0.08
            break

    return penalty


class RecommendationService:
    """Rank products using text similarity and occasion-specific signals."""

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
        """Build or refresh the TF-IDF index when the catalog changes."""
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
            logger.warning(
                "TF-IDF index could not be built: no usable product text."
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
            "TF-IDF index built for %d products and %d features.",
            len(products),
            len(vectorizer.get_feature_names_out()),
        )

    def _select_diverse_results(
        self,
        candidates: list[dict[str, Any]],
        limit: int,
    ) -> list[dict[str, Any]]:
        """Select high-relevance results while discouraging repetition."""
        remaining = candidates.copy()
        selected: list[dict[str, Any]] = []

        while remaining and len(selected) < limit:
            best_candidate = max(
                remaining,
                key=lambda candidate: (
                    candidate["score"]
                    - _calculate_diversity_penalty(
                        candidate,
                        selected,
                    )
                ),
            )

            selected.append(best_candidate)
            remaining.remove(best_candidate)

        return selected

    def recommend(
        self,
        occasion: str,
        products: list[dict[str, Any]],
        limit: int | None = None,
    ) -> list[dict[str, Any]]:
        """Return ranked, diverse recommendations for an occasion."""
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

        # Unknown occasions must contain at least one meaningful query term.
        if profile is None:
            distinctive_terms = _get_distinctive_query_terms(
                cleaned_occasion
            )

            if not distinctive_terms:
                logger.info(
                    "No distinctive terms found for unknown occasion '%s'.",
                    cleaned_occasion,
                )
                return []

            related_terms = distinctive_terms
            product_terms = distinctive_terms
            exact_terms: tuple[str, ...] = ()
            excluded_terms: tuple[str, ...] = ()
        else:
            related_terms = profile["related_terms"]
            product_terms = profile["product_terms"]
            exact_terms = profile["exact_terms"]
            excluded_terms = profile["excluded_terms"]

        expanded_query = " ".join(
            (cleaned_occasion, *related_terms)
        )

        self._ensure_index(products)

        if self.vectorizer is None or self.product_matrix is None:
            return []

        query_vector = self.vectorizer.transform([expanded_query])

        similarities = cosine_similarity(
            query_vector,
            self.product_matrix,
        ).flatten()

        candidates: list[dict[str, Any]] = []

        for index, product in enumerate(self.indexed_products):
            product_text = _normalize_text(
                str(product.get("searchable_text", ""))
            )

            # Avoid recommending a product explicitly associated with
            # a conflicting occasion unless it also names the target.
            has_exact_match = any(
                _contains_term(product_text, term)
                for term in exact_terms
            )

            has_conflict = any(
                _contains_term(product_text, term)
                for term in excluded_terms
            )

            if has_conflict and not has_exact_match:
                continue

            matched_terms = [
                term for term in product_terms
                if _contains_term(product_text, term)
            ]

            if profile is None:
                # Unknown occasions need at least one distinctive word
                # to appear in the product text.
                if not matched_terms:
                    continue

                keyword_score = min(
                    len(matched_terms) / 2.0,
                    1.0,
                )
                exact_match = False
            else:
                keyword_score, matched_terms, exact_match = (
                    _calculate_keyword_score(
                        product_text,
                        profile,
                    )
                )

            similarity_score = float(similarities[index])

            # Exact occasion mentions receive a stronger keyword signal.
            final_score = (
                0.65 * similarity_score
                + 0.35 * keyword_score
            )

            if exact_match:
                final_score = min(final_score + 0.10, 1.0)

            if final_score < self.settings.min_relevance_score:
                continue

            candidates.append(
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
                "exact_match=%s, final=%.4f, matched_terms=%s",
                product["title"],
                similarity_score,
                keyword_score,
                exact_match,
                final_score,
                matched_terms,
            )

        # First sort by relevance. Diversity selection then balances
        # relevance with category and title repetition.
        candidates.sort(
            key=lambda item: (
                item["score"],
                item["title"].lower(),
            ),
            reverse=True,
        )

        recommendations = self._select_diverse_results(
        candidates,
        result_limit,
        )

        # Keep the displayed relevance scores in descending order.
        recommendations.sort(
        key=lambda item: item["score"],
        reverse=True,
        )

        logger.info(
            "Generated %d recommendations for '%s' from %d candidates.",
            len(recommendations),
            cleaned_occasion,
            len(candidates),
        )

        return recommendations


@lru_cache(maxsize=1)
def get_recommendation_service() -> RecommendationService:
    """Return a cached recommendation service instance."""
    return RecommendationService()
