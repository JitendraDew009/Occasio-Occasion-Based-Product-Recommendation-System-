import json
from types import SimpleNamespace

from app.services.catalog import (
    CatalogService,
    normalize_product,
    _extract_image_url,
)


def test_normalize_product_returns_expected_fields():
    raw_product = {
        "id": "product-001",
        "name": "Rose Bouquet",
        "shortDescription": "Beautiful red roses",
        "description": "A premium bouquet of red roses",
        "slug": "rose-bouquet",
        "mainImage": "https://example.com/rose.jpg",
        "brand": "Occasio",
        "price": "999",
    }

    product = normalize_product(raw_product)

    assert product is not None
    assert product["product_id"] == "product-001"
    assert product["title"] == "Rose Bouquet"
    assert product["category"] == "Flowers"
    assert product["description"] == "Beautiful red roses"
    assert product["image_url"] == "https://example.com/rose.jpg"
    assert product["brand"] == "Occasio"
    assert product["price"] == "999"


def test_normalize_product_rejects_missing_id_or_name():
    missing_id = normalize_product({
        "name": "Birthday Gift",
    })

    missing_name = normalize_product({
        "id": "product-002",
    })

    assert missing_id is None
    assert missing_name is None


def test_extract_image_url_supports_string_and_dictionary():
    string_image = _extract_image_url(
        "https://example.com/image.jpg"
    )

    dictionary_image = _extract_image_url({
        "url": "https://example.com/product.jpg"
    })

    missing_image = _extract_image_url(None)

    assert string_image == "https://example.com/image.jpg"
    assert dictionary_image == "https://example.com/product.jpg"
    assert missing_image is None


def test_catalog_loads_only_active_and_approved_products(
    tmp_path,
):
    dataset = [
        {
            "id": "product-001",
            "name": "Birthday Cake",
            "status": "ACTIVE",
            "isApproved": True,
        },
        {
            "id": "product-002",
            "name": "Wedding Gift",
            "status": "INACTIVE",
            "isApproved": True,
        },
        {
            "id": "product-003",
            "name": "Diwali Hamper",
            "status": "ACTIVE",
            "isApproved": False,
        },
    ]

    dataset_path = tmp_path / "products.json"
    dataset_path.write_text(
        json.dumps(dataset),
        encoding="utf-8",
    )

    service = CatalogService()
    service.settings = SimpleNamespace(
        products_file_path=dataset_path
    )

    products = service.load_products()

    assert len(products) == 1
    assert products[0]["product_id"] == "product-001"


def test_catalog_rejects_invalid_json(tmp_path):
    dataset_path = tmp_path / "products.json"
    dataset_path.write_text(
        "{ invalid json",
        encoding="utf-8",
    )

    service = CatalogService()
    service.settings = SimpleNamespace(
        products_file_path=dataset_path
    )

    try:
        service.load_products()
        assert False, "Expected ValueError was not raised"
    except ValueError as error:
        assert "invalid JSON" in str(error)
