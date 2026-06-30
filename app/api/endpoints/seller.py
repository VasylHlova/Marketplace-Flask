from flask import Blueprint, request
from flask_pydantic import validate

from app.api.dependencies.current_user import require_user
from app.api.dependencies.services import get_order_service, get_user_service
from app.db.database import db
from app.schemas.order import SellerSummaryRespond
from app.schemas.user import UserRespond, UsersRespond

router = Blueprint("seller", __name__, url_prefix="/sellers")


@router.route("/", methods=["GET"])
@require_user
@validate()
def list_sellers():
    limit = request.args.get("limit", 100, type=int)
    offset = request.args.get("offset", 0, type=int)
    service = get_user_service(db.session)
    sellers, count = service.get_sellers(limit=limit, offset=offset)
    return UsersRespond(data=[UserRespond.model_validate(s) for s in sellers], count=count)


@router.route("/<seller_id>/summary", methods=["GET"])
@require_user
@validate()
def get_seller_summary(seller_id: str):
    service = get_order_service(db.session)
    summary = service.get_seller_summary(seller_id=seller_id)
    return SellerSummaryRespond.model_validate(summary)
