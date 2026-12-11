from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "Occasio API",
    }


def test_occasions_endpoint():
    response = client.get("/api/v1/occasions/")

    assert response.status_code == 200

    data = response.json()

    assert "occasions" in data
    assert "Birthday" in data["occasions"]
    assert "Diwali" in data["occasions"]
    assert "Wedding" in data["occasions"]
    assert len(data["occasions"]) == 15


def test_recommendations_endpoint():
    response = client.post(
        "/api/v1/recommendations/",
        json={
            "occasion": "Diwali",
            "limit": 5,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["occasion"] == "Diwali"
    assert data["total"] > 0
    assert len(data["recommendations"]) == data["total"]

    first_product = data["recommendations"][0]

    assert "product_id" in first_product
    assert "title" in first_product
    assert "category" in first_product
    assert "description" in first_product
    assert "score" in first_product


def test_recommendations_reject_missing_occasion():
    response = client.post(
        "/api/v1/recommendations/",
        json={
            "limit": 5,
        },
    )

    assert response.status_code == 422


def test_recommendations_reject_empty_occasion():
    response = client.post(
        "/api/v1/recommendations/",
        json={
            "occasion": "",
            "limit": 5,
        },
    )

    assert response.status_code == 422


def test_recommendations_reject_invalid_limit():
    response = client.post(
        "/api/v1/recommendations/",
        json={
            "occasion": "Diwali",
            "limit": 100,
        },
    )

    assert response.status_code == 422
