from typing import Any

from flask import Blueprint, g
from flask_pydantic import validate

from app.api.dependencies.current_user import require_user
from app.api.dependencies.policies import get_user_policies
from app.api.dependencies.services import get_media_service, get_user_service
from app.schemas.media import UploadUrlRequest, UploadUrlResponse
from app.schemas.user import UpdatePassword, UserRegister, UserRespond, UserUpdateSelf
from app.db.database import db

router = Blueprint('user', __name__, url_prefix="/users")


@router.post("/signup")
@validate()
def register_user(body: UserRegister) -> Any:
    service = get_user_service(db.session)
    user = service.create(email=body.email, password=body.password, role=body.role.value)
    return UserRespond.model_validate(user)


@router.get("/self")
@validate()
@require_user
def read_user_self() -> Any:
    return UserRespond.model_validate(g.current_user)


@router.patch("/self")
@validate()
@require_user
def update_user_self(body: UserUpdateSelf) -> Any:
    service = get_user_service(db.session)
    policies = get_user_policies()
    
    user = service.get_by_id(g.current_user.id)
    policies.update.apply(g.current_user, user)
    
    updated_user = service.update(user_id=g.current_user.id, update_data=body.model_dump(exclude_unset=True))
    return UserRespond.model_validate(updated_user)


@router.patch("/me/password")
@validate()
@require_user
def update_password(body: UpdatePassword) -> Any:
    service = get_user_service(db.session)
    
    updated_user = service.update_password(
        user=g.current_user, current_password=body.current_password, new_password=body.new_password
    )
    return UserRespond.model_validate(updated_user)


@router.delete("/self")
@validate()
@require_user
def delete_user_self() -> Any:
    service = get_user_service(db.session)
    policies = get_user_policies()
    
    user = service.get_by_id(g.current_user.id)
    policies.delete.apply(g.current_user, user)
    service.delete(user_id=g.current_user.id)
    return "", 204


@router.post("/self/avatar-upload-url")
@validate()
@require_user
def get_avatar_upload_url(body: UploadUrlRequest) -> Any:
    media_service = get_media_service()
    
    object_key = f"avatars/{g.current_user.id}/{body.file_name}"
    presigned_data = media_service.generate_presigned_upload_post(
        object_name=object_key, file_type=body.file_type
    )
    response = UploadUrlResponse(url=presigned_data["url"], fields=presigned_data["fields"])
    return response
