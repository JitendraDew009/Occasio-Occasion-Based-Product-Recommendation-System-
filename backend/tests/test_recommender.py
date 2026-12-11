
from app.services.recommender import RecommendationService


def create_product(
    product_id,
    title,
    category,
    description,
    searchable_text,
):
    return {
        "product_id": product_id,
        "title": title,
        "category": category,
        "description": description,
        "image_url": None,
        "searchable_text": searchable_text,
    }


def create_test_catalog():
    return [
        create_product(
            "p1",
            "Diwali Dry Fruits Hamper",
            "Gift Hampers",
            "Premium Diwali dry fruits gift hamper",
            "Diwali dry fruits hamper premium gift box festive",
        ),
        create_product(
            "p2",
            "Diwali Luxury Gift Box",
            "Gift Hampers",
            "Luxury gift box for Diwali",
            "Diwali luxury gift box deepavali celebration",
        ),
        create_product(
            "p3",
            "Birthday Cake",
            "Chocolates & Sweets",
            "Delicious birthday cake",
            "Birthday cake birthday celebration chocolate",
        ),
        create_product(
            "p4",
            "Wedding Couple Mugs",
            "Gifts",
            "Personalized mugs for couples",
            "Wedding couple mugs marriage personalized gift",
        ),
        create_product(
            "p5",
            "Office Stationery Set",
            "Office & Stationery",
            "Professional stationery gift set",
            "Office stationery professional notebook pen",
        ),
    ]


def test_diwali_returns_relevant_products():
    service = RecommendationService()
    products = create_test_catalog()

    results = service.recommend(
        occasion="Diwali",
        products=products,
        limit=5,
    )

    assert len(results) > 0
    assert results[0]["product_id"] == "p1"
    assert all("diwali" in product["title"].lower()
               for product in results[:2])


def test_recommendations_are_sorted_by_score():
    service = RecommendationService()
    products = create_test_catalog()

    results = service.recommend(
        occasion="Diwali",
        products=products,
        limit=5,
    )

    scores = [product["score"] for product in results]

    assert scores == sorted(scores, reverse=True)


def test_recommendation_limit_is_respected():
    service = RecommendationService()
    products = create_test_catalog()

    results = service.recommend(
        occasion="Diwali",
        products=products,
        limit=1,
    )

    assert len(results) <= 1


def test_unknown_occasion_without_matching_terms_returns_empty():
    service = RecommendationService()
    products = create_test_catalog()

    results = service.recommend(
        occasion="Quantum Celebration",
        products=products,
        limit=5,
    )

    assert results == []


def test_empty_occasion_returns_empty():
    service = RecommendationService()
    products = create_test_catalog()

    results = service.recommend(
        occasion="   ",
        products=products,
    )

    assert results == []


def test_empty_product_catalog_returns_empty():
    service = RecommendationService()

    results = service.recommend(
        occasion="Diwali",
        products=[],
    )

    assert results == []


def test_result_scores_are_within_valid_range():
    service = RecommendationService()
    products = create_test_catalog()

    results = service.recommend(
        occasion="Diwali",
        products=products,
        limit=5,
    )

    for product in results:
        assert 0.0 <= product["score"] <= 1.0
