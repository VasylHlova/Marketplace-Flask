from flask import Blueprint, request, g
from flask_sock import Sock
from flask_pydantic import validate
from pydantic import BaseModel, ValidationError
import json
import jwt

from app.api.dependencies.current_user import require_user, require_buyer
from app.api.dependencies.policies import get_chat_policies
from app.api.dependencies.services import get_chat_service, get_media_service
from app.core.exceptions import ForbiddenError, UnauthorizedError, NotFoundError
from app.core.websockets import websocket_manager
from app.db.database import db
from app.schemas.chat import ChatMessageCreate, ChatMessageRespond, ChatRoomCreate, ChatRoomRespond
from app.schemas.media import UploadUrlRequest, UploadUrlResponse
from app.models.user import User
from app.core.config import settings
from app.schemas.token import TokenPayload

router = Blueprint("chat", __name__)
sock = Sock()


@router.post("/")
@validate()
@require_buyer
def create_chat_room(body: ChatRoomCreate):
    service = get_chat_service(db.session)
    room = service.create_room(body.seller_id, g.current_user)
    return ChatRoomRespond.model_validate(room), 201


class ChatHistoryQuery(BaseModel):
    limit: int = 50
    offset: int = 0


@router.get("/<room_id>/history")
@validate()
@require_user
def get_chat_history(room_id: str, query: ChatHistoryQuery):
    service = get_chat_service(db.session)
    policies = get_chat_policies()
    
    room = service.get_room(room_id)
    policies.read.apply(g.current_user, room)
    
    history = service.get_chat_history(room_id, query.limit, query.offset)
    return [ChatMessageRespond.model_validate(m).model_dump() for m in history]


@router.post("/<room_id>/attachment-url")
@validate()
@require_user
def get_chat_attachment_upload_url(room_id: str, body: UploadUrlRequest):
    chat_service = get_chat_service(db.session)
    policies = get_chat_policies()
    media_service = get_media_service()
    
    room = chat_service.get_room(room_id)
    policies.read.apply(g.current_user, room)
    
    object_key = f"chats/{room_id}/{g.current_user.id}/{body.file_name}"
    presigned_data = media_service.generate_presigned_upload_post(
        object_name=object_key, file_type=body.file_type
    )
    
    return UploadUrlResponse(url=presigned_data["url"], fields=presigned_data["fields"])


def get_user_from_token(token: str):
    if not token:
        raise UnauthorizedError("Not authenticated")
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        token_data = TokenPayload(**payload)
    except (jwt.exceptions.InvalidTokenError, ValidationError):
        raise UnauthorizedError("Could not validate credentials")
    user = db.session.get(User, token_data.sub)
    if not user:
        raise NotFoundError("User not found")
    return user


@sock.route("/<room_id>")
def websocket_chat_endpoint(ws, room_id: str):
    token = request.args.get("token")
    try:
        current_user = get_user_from_token(token)
    except Exception:
        ws.close(1008)
        return

    chat_service = get_chat_service(db.session)
    chat_policies = get_chat_policies()
    try:
        room = chat_service.get_room(room_id)
        chat_policies.read.apply(current_user, room)
    except ForbiddenError:
        ws.close(1008)
        return

    websocket_manager.connect(ws, room_id, str(current_user.id))
    try:
        while True:
            data = ws.receive()
            if data is None:
                break
            try:
                validated_data = ChatMessageCreate(text=data)
            except ValidationError:
                ws.send(json.dumps({"error": "Invalid message format"}))
                continue
                
            new_message = chat_service.save_message(
                room_id=room_id,
                text=validated_data.text,
                current_user=current_user,
                attachment_url=validated_data.attachment_url,
            )
            message_payload = ChatMessageRespond.model_validate(new_message).model_dump(mode="json")
            websocket_manager.broadcast_to_room(room_id, message_payload)
    except Exception:
        pass
    finally:
        websocket_manager.disconnect(ws, room_id, str(current_user.id))
