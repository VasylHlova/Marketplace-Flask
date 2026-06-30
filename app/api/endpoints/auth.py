from flask import Blueprint, request, jsonify, make_response
from flask_pydantic import validate
from pydantic import BaseModel

from app.api.dependencies.services import get_auth_service
from app.db.database import db
from app.core.config import settings
from app.core.exceptions import UnauthorizedError
from app.schemas.token import Token

router = Blueprint("auth", __name__)


class AuthForm(BaseModel):
    username: str
    password: str


@router.post("/login")
@validate()
def login(form: AuthForm):
    service = get_auth_service(db.session)
    access_token, refresh_token = service.login(
        email=form.username, password=form.password
    )
    
    response = jsonify(Token(access_token=access_token).model_dump())
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=settings.ENVIRONMENT == "prod",
        samesite="lax",
        max_age=30 * 24 * 60 * 60,
    )
    return response


@router.post("/logout")
def logout():
    token = request.cookies.get("refresh_token")
    service = get_auth_service(db.session)
    
    if token:
        service.logout(token)
        
    response = make_response("", 204)
    response.delete_cookie("refresh_token")
    return response


@router.post("/refresh")
def refresh():
    token = request.cookies.get("refresh_token")
    if not token:
        raise UnauthorizedError("Refresh token missing")
        
    service = get_auth_service(db.session)
    access_token, new_refresh_token = service.refresh(token)
    
    response = jsonify(Token(access_token=access_token).model_dump())
    response.set_cookie(
        key="refresh_token",
        value=new_refresh_token,
        httponly=True,
        secure=settings.ENVIRONMENT == "prod",
        samesite="lax",
        max_age=30 * 24 * 60 * 60,
    )
    return response
