import pytest
from flask.testing import FlaskClient

from app.models.user import User


@pytest.mark.integration
def test_login(client: FlaskClient, test_user_with_password: User):
    response = client.post(
        "/login",
        data={"username": test_user_with_password.email, "password": "oldpassword"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert response.status_code == 200
    assert "access_token" in response.json
    
    set_cookie_headers = response.headers.getlist("Set-Cookie")
    assert any("refresh_token=" in h for h in set_cookie_headers)


@pytest.mark.integration
def test_refresh_token(client: FlaskClient, test_user_with_password: User):
    client.post(
        "/login",
        data={"username": test_user_with_password.email, "password": "oldpassword"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    # The client automatically stores the refresh_token cookie
    response = client.post("/refresh")
    assert response.status_code == 200
    assert "access_token" in response.json


@pytest.mark.integration
def test_logout(client: FlaskClient, test_user_with_password: User):
    client.post(
        "/login",
        data={"username": test_user_with_password.email, "password": "oldpassword"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    response = client.post("/logout")
    assert response.status_code == 204
    set_cookie_headers = response.headers.getlist("Set-Cookie")
    # Verify cookie is cleared (e.g. Expires in the past or Max-Age=0 or empty string)
    assert any("refresh_token=" in h and ("Expires" in h or "Max-Age=0" in h or '""' in h) for h in set_cookie_headers)
