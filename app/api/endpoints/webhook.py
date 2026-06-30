from flask import Blueprint, request, jsonify

from app.api.dependencies.services import get_media_service

router = Blueprint("webhook", __name__, url_prefix="/webhooks")


@router.post("/minio")
def minio_webhook():
    try:
        payload = request.get_json()
        if payload is None:
            raise ValueError()
    except Exception:
        return jsonify({"status": "ignored", "detail": "Invalid JSON"}), 200

    media_service = get_media_service()
    media_service.process_webhook_payload(payload)

    return jsonify({"status": "success"})
