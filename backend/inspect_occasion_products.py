
from app.services.catalog import get_catalog_service

products = get_catalog_service().load_products()

keywords = {
    "BIRTHDAY": [
        "birthday", "cake", "balloon", "personalized",
        "story", "celebration", "party",
    ],
    "DIWALI": [
        "diwali", "deepavali", "diya", "dry fruits",
        "hamper", "festive", "festival",
    ],
}

for occasion, terms in keywords.items():
    print(f"\n{'=' * 55}")
    print(f"PRODUCT AUDIT: {occasion}")
    print("=" * 55)

    matches = []

    for product in products:
        text = product["searchable_text"].lower()

        matched = [
            term for term in terms
            if term in text
        ]

        if matched:
            matches.append((product, matched))

    for product, matched in matches:
        print(
            f"{product['title']} | "
            f"Category: {product['category']} | "
            f"Matched: {', '.join(matched)}"
        )

    print(f"\nTotal matching products: {len(matches)}")
