
from app.services.catalog import get_catalog_service
from app.services.recommender import RecommendationService


def main():
    products = get_catalog_service().load_products()
    engine = RecommendationService()

    occasions = [
        "Birthday",
        "Wedding",
        "Diwali",
        "Valentine's Day",
        "Office Party",
    ]

    for occasion in occasions:
        print(f"\n{'=' * 55}")
        print(f"RECOMMENDATIONS FOR: {occasion.upper()}")
        print("=" * 55)

        results = engine.recommend(
            occasion=occasion,
            products=products,
            limit=5,
        )

        if not results:
            print("No relevant products found.")
            continue

        for rank, product in enumerate(results, start=1):
            print(
                f"{rank}. {product['title']} "
                f"| Category: {product['category']} "
                f"| Score: {product['score']:.4f}"
            )


if __name__ == "__main__":
    main()
