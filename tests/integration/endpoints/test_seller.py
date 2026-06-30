from datetime import timedelta

import pytest
from flask.testing import FlaskClient

from app.core.config import settings
from app.core.enums.user import UserRole
from app.core.security import create_access_token
from app.models.user import User
from tests.factories import OrderFactory, OrderItemFactory, ProductFactory, UserFactory


@pytest.mark.integration
def test_seller_summary_by_id(authorized_client: FlaskClient, test_user: User, db_session):
    product = ProductFactory(seller_id=str(test_user.id))
    db_session.add(product)
    db_session.commit()
    order = OrderFactory(buyer_id=str(test_user.id))
    db_session.add(order)
    db_session.commit()
    item = OrderItemFactory(
        order_id=str(order.id), product_id=str(product.id), quantity=2, price_at_purchase=50.0
    )
    db_session.add(item)
    db_session.commit()
    response = authorized_client.get(f"/sellers/{test_user.id}/summary")
    assert response.status_code == 200
    data = response.json
    assert data["seller_id"] == str(test_user.id)
    assert data["total_revenue"] == 100.0
    assert data["total_orders"] == 1


@pytest.mark.integration
def test_seller_summary_requires_auth(client: FlaskClient):
    response = client.get("/sellers/some-seller-id/summary")
    assert response.status_code in (401, 403)


@pytest.mark.integration
def test_seller_summary_accessible_by_buyer(client: FlaskClient, test_user: User, db_session):
    buyer = UserFactory(role=UserRole.BUYER.value)
    db_session.add(buyer)
    db_session.commit()
    access_token = create_access_token(
        subject=str(buyer.id), expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    response = client.get(
        f"/sellers/{test_user.id}/summary",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    assert response.status_code == 200
    assert response.json["seller_id"] == str(test_user.id)


@pytest.mark.integration
def test_list_sellers(authorized_client: FlaskClient, db_session):
    seller = UserFactory(role=UserRole.SELLER.value)
    db_session.add(seller)
    db_session.commit()
    response = authorized_client.get("/sellers/?limit=10&offset=0")
    assert response.status_code == 200
    data = response.json
    assert data["count"] >= 1
    assert any(s["id"] == str(seller.id) for s in data["data"])


@pytest.mark.integration
def test_list_sellers_requires_auth(client: FlaskClient):
    response = client.get("/sellers/?limit=10&offset=0")
    assert response.status_code in (401, 403)
