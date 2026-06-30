from functools import wraps
from typing import Optional

import jwt
from flask import request, g
from pydantic import ValidationError

from app.db.database import db
from app.core.config import settings
from app.core.exceptions import NotFoundError, UnauthorizedError, ForbiddenError
from app.models.user import User
from app.schemas.token import TokenPayload
from app.core.enums.user import UserRole


def get_token_from_request() -> Optional[str]:
    auth_header = request.headers.get("Authorization")
    if auth_header:
        parts = auth_header.split()
        if len(parts) == 2 and parts[0].lower() == "bearer":
            return parts[1]
            
    if "token" in request.args:
        return request.args.get("token")
        
    return None


def get_current_user() -> User:
    token = get_token_from_request()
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


def require_user(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        g.current_user = get_current_user()
        return f(*args, **kwargs)
    return decorated


def require_role(role: UserRole):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            user = get_current_user()
            if user.role != role:
                raise ForbiddenError("Only authorized roles can perform this action")
            g.current_user = user
            return f(*args, **kwargs)
        return decorated
    return decorator


require_buyer = require_role(UserRole.BUYER)
require_seller = require_role(UserRole.SELLER)
