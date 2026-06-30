import pytest
from flask.testing import FlaskClient

from app.core.enums.order import OrderStatus
from app.models.order import Order
from app.models.product import Product
from tests.factories import OrderItemFactory


@pytest.mark.integration
def test_read_orders(authorized_client: FlaskClient, test_order: Order):
    response = authorized_client.get("/orders/?limit=10&offset=0")
    assert response.status_code == 200
    data = response.json
    assert data["count"] >= 1
    assert any(o["id"] == str(test_order.id) for o in data["data"])


@pytest.mark.integration
def test_read_order(authorized_client: FlaskClient, test_order: Order):
    response = authorized_client.get(f"/orders/{test_order.id}")
    assert response.status_code == 200
    assert response.json["id"] == str(test_order.id)


@pytest.mark.integration
def test_create_order(authorized_client: FlaskClient, test_product: Product):
    response = authorized_client.post(
        "/orders/", json={"items": [{"product_id": str(test_product.id), "quantity": 1}]}
    )
    assert response.status_code == 201
    data = response.json
    assert "id" in data


@pytest.mark.integration
def test_cancel_order(authorized_client: FlaskClient, test_order: Order):
    response = authorized_client.patch(f"/orders/{test_order.id}/cancel")
    assert response.status_code == 200
    assert response.json["status"] == OrderStatus.CANCELED.value


@pytest.mark.integration
def test_complete_order(authorized_client: FlaskClient, test_order: Order):
    response = authorized_client.patch(f"/orders/{test_order.id}/complete")
    assert response.status_code == 200
    assert response.json["status"] == OrderStatus.COMPLETED.value


@pytest.mark.integration
def test_read_order_items(
    authorized_client: FlaskClient, db_session, test_order: Order, test_product: Product
):
    item = OrderItemFactory(order_id=str(test_order.id), product_id=str(test_product.id))
    db_session.add(item)
    db_session.commit()
    response = authorized_client.get(f"/orders/{test_order.id}/items?limit=10&offset=0")
    assert response.status_code == 200
    data = response.json
    assert len(data) >= 1
    assert any(i["id"] == str(item.id) for i in data)
