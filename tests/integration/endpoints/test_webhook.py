import pytest
from flask.testing import FlaskClient


def _make_payload(key: str, event: str = "s3:ObjectCreated:Put") -> dict:
    return {"Records": [{"eventName": event, "s3": {"object": {"key": key}}}]}


@pytest.mark.integration
def test_minio_webhook_product_triggers_task(client: FlaskClient, mocker, faker):
    mock_task = mocker.patch("app.services.media.process_media_task")
    product_id = faker.uuid4()
    payload = _make_payload(f"products/{product_id}/img.jpg")

    response = client.post("/webhooks/minio", json=payload)

    assert response.status_code == 200
    assert response.json == {"status": "success"}
    mock_task.delay.assert_called_once_with(
        entity_id=product_id,
        entity_type="product",
        original_media_path=f"products/{product_id}/img.jpg",
    )


@pytest.mark.integration
def test_minio_webhook_avatar_triggers_task(client: FlaskClient, mocker, faker):
    mock_task = mocker.patch("app.services.media.process_media_task")
    user_id = faker.uuid4()
    payload = _make_payload(f"avatars/{user_id}/avatar.jpg")

    response = client.post("/webhooks/minio", json=payload)

    assert response.status_code == 200
    mock_task.delay.assert_called_once_with(
        entity_id=user_id,
        entity_type="user",
        original_media_path=f"avatars/{user_id}/avatar.jpg",
    )


@pytest.mark.integration
def test_minio_webhook_chat_triggers_task(client: FlaskClient, mocker, faker):
    mock_task = mocker.patch("app.services.media.process_media_task")
    room_id = faker.uuid4()
    user_id = faker.uuid4()
    key = f"chats/{room_id}/{user_id}/photo.jpg"

    response = client.post("/webhooks/minio", json=_make_payload(key))

    assert response.status_code == 200
    mock_task.delay.assert_called_once_with(
        entity_id=room_id,
        entity_type="chat",
        original_media_path=key,
    )


@pytest.mark.integration
def test_minio_webhook_ignores_webp(client: FlaskClient, mocker, faker):
    mock_task = mocker.patch("app.services.media.process_media_task")
    product_id = faker.uuid4()

    response = client.post(
        "/webhooks/minio", json=_make_payload(f"products/{product_id}/img.webp")
    )

    assert response.status_code == 200
    mock_task.delay.assert_not_called()


@pytest.mark.integration
def test_minio_webhook_ignores_delete_event(client: FlaskClient, mocker, faker):
    mock_task = mocker.patch("app.services.media.process_media_task")
    product_id = faker.uuid4()

    response = client.post(
        "/webhooks/minio",
        json=_make_payload(f"products/{product_id}/img.jpg", event="s3:ObjectRemoved:Delete"),
    )

    assert response.status_code == 200
    mock_task.delay.assert_not_called()


@pytest.mark.integration
def test_minio_webhook_empty_payload(client: FlaskClient, mocker):
    mock_task = mocker.patch("app.services.media.process_media_task")

    response = client.post("/webhooks/minio", json={})

    assert response.status_code == 200
    mock_task.delay.assert_not_called()


@pytest.mark.integration
def test_minio_webhook_invalid_json(client: FlaskClient):
    response = client.post(
        "/webhooks/minio",
        data=b"not json at all",
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 200
    assert response.json == {"status": "ignored", "detail": "Invalid JSON"}
