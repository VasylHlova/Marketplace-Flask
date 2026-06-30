import uuid
from datetime import timedelta

import pytest
from flask.testing import FlaskClient

from app.core.config import settings
from app.core.enums.user import UserRole
from app.core.security import create_access_token
from app.models.user import User


@pytest.mark.integration
def test_register_user(client: FlaskClient):
    unique_email = f"test_{uuid.uuid4()}@example.com"
    response = client.post(
        "/users/signup",
        json={"email": unique_email, "password": "password123", "role": UserRole.BUYER.value},
    )
    assert response.status_code == 200
    assert response.json["email"] == unique_email


@pytest.mark.integration
def test_read_user_self(authorized_client: FlaskClient, test_user: User):
    response = authorized_client.get("/users/self")
    assert response.status_code == 200
    assert response.json["email"] == test_user.email


@pytest.mark.integration
def test_update_user_self(authorized_client: FlaskClient, test_user: User):
    new_email = f"updated_{uuid.uuid4()}@example.com"
    response = authorized_client.patch("/users/self", json={"email": new_email})
    assert response.status_code == 200
    assert response.json["email"] == new_email


@pytest.mark.integration
def test_delete_user_self(authorized_client: FlaskClient, test_user: User):
    response = authorized_client.delete("/users/self")
    assert response.status_code == 204


@pytest.mark.integration
def test_update_password(client: FlaskClient, test_user_with_password: User):
    access_token = create_access_token(
        subject=str(test_user_with_password.id),
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    response = client.patch(
        "/users/me/password",
        json={"current_password": "oldpassword", "new_password": "newpassword123"},
        headers={"Authorization": f"Bearer {access_token}"}
    )
    assert response.status_code == 200


@pytest.mark.integration
def test_get_avatar_upload_url(authorized_client: FlaskClient, test_user: User):
    response = authorized_client.post(
        "/users/self/avatar-upload-url", json={"file_name": "avatar.png", "file_type": "image/png"}
    )
    assert response.status_code == 200
    data = response.json
    assert "url" in data
    assert "fields" in data
    assert "Content-Type" in data["fields"]
