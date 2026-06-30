import pytest
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.user import User
from tests.factories import ProductFactory, UserFactory


@pytest.mark.integration
def test_media_repo_get_active_urls(media_repo, db_session: Session, faker):
    user: User = UserFactory(avatar_url=f"http://example.com/{faker.uuid4()}.jpg")  # type: ignore[assignment]
    db_session.add(user)

    product: Product = ProductFactory(
        seller_id=user.id, image_url=f"http://example.com/{faker.uuid4()}.jpg"
    )  # type: ignore[assignment]
    db_session.add(product)

    db_session.commit()

    active_urls = media_repo.get_active_urls()
    assert user.avatar_url in active_urls
    assert product.image_url in active_urls


@pytest.mark.integration
def test_media_repo_update_product_media(media_repo, db_session: Session, faker):
    user: User = UserFactory()  # type: ignore[assignment]
    db_session.add(user)
    db_session.flush()

    product: Product = ProductFactory(seller_id=user.id, image_url="old_url")  # type: ignore[assignment]
    db_session.add(product)
    db_session.commit()

    new_url = f"http://example.com/{faker.uuid4()}.jpg"
    media_repo.update_product_media(product.id, new_url)

    db_session.refresh(product)
    assert product.image_url == new_url
