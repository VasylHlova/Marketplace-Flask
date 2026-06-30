import pytest
from flask.testing import FlaskClient

from app.models.product import Product
from app.models.user import User
from tests.factories import ProductFactory


@pytest.mark.integration
def test_create_product(seller_client: FlaskClient, test_seller: User):
    response = seller_client.post(
        "/products/", json={"name": "New Item", "price": 10.5, "stock": 100}
    )
    assert response.status_code == 201
    data = response.json
    assert data["name"] == "New Item"
    assert data["price"] == 10.5
    assert data["stock"] == 100
    assert "id" in data


@pytest.mark.integration
def test_read_products_public_no_auth(client: FlaskClient, test_product: Product):
    response = client.get("/products/?limit=10&offset=0")
    assert response.status_code == 200
    data = response.json
    assert data["count"] >= 1
    assert any(p["id"] == str(test_product.id) for p in data["data"])


@pytest.mark.integration
def test_read_products_with_price_filter(client: FlaskClient, test_product: Product):
    response = client.get(
        f"/products/?limit=10&offset=0&min_price={test_product.price}&max_price={test_product.price}"
    )
    assert response.status_code == 200
    data = response.json
    assert data["count"] >= 1


@pytest.mark.integration
def test_read_product(seller_client: FlaskClient, test_product: Product):
    response = seller_client.get(f"/products/{test_product.id}")
    assert response.status_code == 200
    assert response.json["id"] == str(test_product.id)


@pytest.mark.integration
def test_update_product(seller_client: FlaskClient, test_seller: User, db_session):
    product = ProductFactory(seller_id=str(test_seller.id))
    db_session.add(product)
    db_session.commit()
    response = seller_client.patch(f"/products/{product.id}", json={"name": "Updated Item"})
    assert response.status_code == 200
    assert response.json["name"] == "Updated Item"


@pytest.mark.integration
def test_delete_product(seller_client: FlaskClient, test_seller: User, db_session):
    product = ProductFactory(seller_id=str(test_seller.id))
    db_session.add(product)
    db_session.commit()
    response = seller_client.delete(f"/products/{product.id}")
    assert response.status_code == 204


@pytest.mark.integration
def test_get_product_image_upload_url(seller_client: FlaskClient, test_seller: User, db_session):
    product = ProductFactory(seller_id=str(test_seller.id))
    db_session.add(product)
    db_session.commit()
    response = seller_client.post(
        f"/products/{product.id}/image-upload-url", json={"file_name": "test.png", "file_type": "image/png"}
    )
    assert response.status_code == 200
    data = response.json
    assert "url" in data
    assert "fields" in data
    assert "Content-Type" in data["fields"]
