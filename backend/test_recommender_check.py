
from app.services.catalog import get_catalog_service
from app.services.recommender import RecommendationService


def main():
    products = get_catalog_service().load_products()
    engine = RecommendationService()

    print("Total eligible products:", len(products))

    # Test 1: Birthday recommendations
    results = engine.recommend("Birthday", products, limit=10)

    print("\nBirthday recommendations:", len(results))

    for product in results:
        print(
            f"{product['score']:.4f} | "
            f"{product['title']} | "
            f"{product['category']}"
        )

    assert len(results) <= 10
    assert all(0 <= p["score"] <= 1 for p in results)

    assert all(
        results[i]["score"] >= results[i + 1]["score"]
        for i in range(len(results) - 1)
    )

    required_fields = {
        "product_id",
        "title",
        "category",
        "description",
        "image_url",
        "score",
    }

    assert all(
        required_fields.issubset(product.keys())
        for product in results
    )

    print("\nBIRTHDAY RANKING TEST PASSED")

    # Test 2: Wedding recommendations
    wedding = engine.recommend("Wedding", products, limit=5)

    assert len(wedding) <= 5

    print("Wedding recommendations:", len(wedding))
    print("WEDDING TEST PASSED")

    # Test 3: Unknown occasion
    unknown = engine.recommend(
        "Quantum Celebration XYZ",
        products,
        limit=10,
    )

    print("Unknown occasion results:", len(unknown))

    print("\nMILESTONE 005 PASSED")


if __name__ == "__main__":
    main()
