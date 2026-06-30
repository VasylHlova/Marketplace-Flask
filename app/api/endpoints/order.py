from typing import Any

from flask import Blueprint, request, g
from flask_pydantic import validate

from app.api.dependencies.current_user import require_buyer, require_user
from app.api.dependencies.policies import get_order_item_policies, get_order_policies
from app.api.dependencies.services import get_order_item_service, get_order_service
from app.core.enums.user import UserRole
from app.db.database import db
from app.schemas.order import (
    OrderBuyerRespond,
    OrderCreate,
    OrderItemRespond,
    OrdersBuyerRespond,
    OrderSellerRespond,
)

router = Blueprint("order", __name__, url_prefix="/orders")


@router.route("/", methods=["GET"])
@validate()
@require_user
def read_orders() -> Any:
    service = get_order_service(db.session)
    policies = get_order_policies()
    
    limit = int(request.args.get("limit", 100))
    offset = int(request.args.get("offset", 0))

    policies.read.apply(g.current_user)
    orders, count = service.get_all_by_buyer(current_user=g.current_user, limit=limit, offset=offset)
    return OrdersBuyerRespond(data=orders, count=count)


@router.route("/<string:order_id>", methods=["GET"])
@validate()
@require_user
def read_order(order_id: str) -> Any:
    service = get_order_service(db.session)
    policies = get_order_policies()

    order = service.get_by_id(order_id=order_id)
    policies.read.apply(g.current_user, order)
    if g.current_user.role == UserRole.SELLER:
        return OrderSellerRespond.model_validate(order)
    return OrderBuyerRespond.model_validate(order)


@router.route("/", methods=["POST"])
@validate()
@require_buyer
def create_order(body: OrderCreate) -> Any:
    service = get_order_service(db.session)
    
    order = service.create_order(
        current_user=g.current_user, items=[item.model_dump() for item in body.items]
    )
    return OrderBuyerRespond.model_validate(order), 201


@router.route("/<string:order_id>/cancel", methods=["PATCH"])
@validate()
@require_buyer
def cancel_order(order_id: str) -> Any:
    service = get_order_service(db.session)
    policies = get_order_policies()

    order = service.get_by_id(order_id=order_id)
    policies.cancel.apply(g.current_user, order)
    order = service.cancel_order(order_id=order_id)
    if g.current_user.role == UserRole.SELLER:
        return OrderSellerRespond.model_validate(order)
    return OrderBuyerRespond.model_validate(order)


@router.route("/<string:order_id>/complete", methods=["PATCH"])
@validate()
@require_buyer
def complete_order(order_id: str) -> Any:
    service = get_order_service(db.session)
    policies = get_order_policies()

    order = service.get_by_id(order_id=order_id)
    policies.complete.apply(g.current_user, order)
    order = service.complete_order(order_id=order_id)
    return OrderBuyerRespond.model_validate(order)


@router.route("/<string:order_id>/items", methods=["GET"])
@validate()
@require_user
def read_order_items(order_id: str) -> Any:
    service = get_order_item_service(db.session)
    order_service = get_order_service(db.session)
    policies = get_order_item_policies()

    limit = int(request.args.get("limit", 100))
    offset = int(request.args.get("offset", 0))

    order = order_service.get_by_id(order_id=order_id)
    policies.item.apply(g.current_user, order)
    
    items = service.get_items(order_id=order_id, limit=limit, offset=offset)
    return [OrderItemRespond.model_validate(item).model_dump() for item in items]
