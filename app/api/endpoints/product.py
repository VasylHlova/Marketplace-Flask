from typing import Optional
from flask import Blueprint, g
from flask_pydantic import validate
from pydantic import BaseModel

from app.db.database import db
from app.api.dependencies.current_user import require_user, require_seller
from app.api.dependencies.policies import get_product_policies
from app.api.dependencies.services import get_product_service, get_media_service
from app.core.enums.user import UserRole
from app.schemas.media import UploadUrlRequest
from app.schemas.product import ProductCreate, ProductOwner, ProductPublic, ProductsPublic, ProductUpdate

router = Blueprint("product", __name__, url_prefix="/products")


class ProductQuery(BaseModel):
    offset: int = 0
    limit: int = 100
    min_price: Optional[float] = None
    max_price: Optional[float] = None


@router.route("/", methods=["GET"])
@validate()
def read_products(query: ProductQuery):
    service = get_product_service(db.session)
    products, count = service.get_all(
        limit=query.limit, offset=query.offset, min_price=query.min_price, max_price=query.max_price
    )
    return ProductsPublic(data=[ProductPublic.model_validate(p) for p in products], count=count)


@router.route("/", methods=["POST"])
@require_seller
@validate()
def create_product(body: ProductCreate):
    service = get_product_service(db.session)
    
    product_obj = service.create(
        seller_id=str(g.current_user.id),
        name=body.name,
        price=body.price,
        stock=body.stock,
        description=body.description,
    )
    return ProductOwner.model_validate(product_obj), 201


class SearchQuery(BaseModel):
    query: str = ""
    offset: int = 0
    limit: int = 100


@router.route("/search", methods=["GET"])
@validate()
def search_products(query: SearchQuery):
    service = get_product_service(db.session)
    products, count = service.search(query=query.query, limit=query.limit, offset=query.offset)
    return ProductsPublic(data=[ProductPublic.model_validate(p) for p in products], count=count)


@router.route("/<product_id>", methods=["GET"])
@require_user
@validate()
def read_product(product_id: str):
    service = get_product_service(db.session)
    policies = get_product_policies()

    product_obj = service.get_by_id(product_id=product_id)
    policies.read.apply(g.current_user, product_obj)
    if g.current_user.role == UserRole.SELLER:
        return ProductOwner.model_validate(product_obj)
    return ProductPublic.model_validate(product_obj)


@router.route("/<product_id>", methods=["PATCH"])
@require_user
@validate()
def update_product(product_id: str, body: ProductUpdate):
    service = get_product_service(db.session)
    policies = get_product_policies()

    product_obj = service.get_by_id(product_id=product_id)
    policies.update.apply(g.current_user, product_obj)
    
    updated_product = service.update(
        product_id=product_id, update_data=body.model_dump(exclude_unset=True)
    )
    return ProductOwner.model_validate(updated_product)


@router.route("/<product_id>", methods=["DELETE"])
@require_user
@validate()
def delete_product(product_id: str):
    service = get_product_service(db.session)
    policies = get_product_policies()

    product_obj = service.get_by_id(product_id=product_id)
    policies.delete.apply(g.current_user, product_obj)
    service.delete(product_id=product_id)
    
    return "", 204


@router.route("/<product_id>/image-upload-url", methods=["POST"])
@require_seller
@validate()
def get_product_image_upload_url(product_id: str, body: UploadUrlRequest):
    product_service = get_product_service(db.session)
    policies = get_product_policies()
    media_service = get_media_service()

    product_obj = product_service.get_by_id(product_id)
    policies.update.apply(g.current_user, product_obj)
    
    object_key = f"products/{product_id}/{body.file_name}"
    presigned_post = media_service.generate_presigned_upload_post(
        object_name=object_key, file_type=body.file_type
    )
    return presigned_post
