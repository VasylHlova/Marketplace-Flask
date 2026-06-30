from datetime import timedelta

import pytest
from flask.testing import FlaskClient
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.enums.user import UserRole
from app.core.security import create_access_token
from app.main import create_app
from app.models.chat import ChatRoom
from app.models.product import Product
from app.models.user import User
from app.repositories.chat import ChatMessageRepository, ChatRoomRepository
from app.repositories.media import SqlMediaRepository
from app.repositories.order import OrderItemRepository, OrderRepository
from app.repositories.product import ProductRepository
from app.repositories.user import UserRepository
from app.storages.client import MinioStorageClient
from tests.factories import ProductFactory, UserFactory
from tests.integration.repositories.base.dummy import DummyRepository


@pytest.fixture
def app():
    from app.main import create_app
    return create_app()


@pytest.fixture
def test_seller(db_session: Session) -> User:
    seller = UserFactory(role=UserRole.SELLER.value)
    db_session.add(seller)
    db_session.commit()
    return seller


@pytest.fixture
def seller_client(client: FlaskClient, test_seller: User) -> FlaskClient:
    access_token = create_access_token(
        subject=str(test_seller.id), expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    client.environ_base["HTTP_AUTHORIZATION"] = f"Bearer {access_token}"
    return client


@pytest.fixture
def test_room(db_session: Session, test_user: User, other_user: User) -> ChatRoom:
    room = ChatRoom(buyer_id=str(test_user.id), seller_id=str(other_user.id))
    db_session.add(room)
    db_session.commit()
    return room


@pytest.fixture
def test_products(db_session: Session, test_user: User) -> list[Product]:
    products = []
    for i in range(5):
        product = ProductFactory(seller_id=str(test_user.id))
        db_session.add(product)
        products.append(product)

    db_session.commit()
    return products


@pytest.fixture
def order_repo(db_session: Session):
    return OrderRepository(db_session)


@pytest.fixture
def order_item_repo(db_session: Session):
    return OrderItemRepository(db_session)


@pytest.fixture
def user_repo(db_session: Session):
    return UserRepository(db_session)


@pytest.fixture
def product_repo(db_session: Session):
    return ProductRepository(db_session)


@pytest.fixture
def chat_room_repo(db_session: Session):
    return ChatRoomRepository(db_session)


@pytest.fixture
def chat_msg_repo(db_session: Session):
    return ChatMessageRepository(db_session)


@pytest.fixture
def dummy_repo(db_session: Session):
    return DummyRepository(db_session)


@pytest.fixture
def media_repo(db_session: Session):
    return SqlMediaRepository(db_session)


@pytest.fixture
def storage_client():
    return MinioStorageClient(
        bucket=settings.MINIO_BUCKET_NAME,
        url=settings.MINIO_URL,
        user=settings.MINIO_ROOT_USER,
        password=settings.MINIO_ROOT_PASSWORD,
    )
