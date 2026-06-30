from collections.abc import Generator
from datetime import timedelta

import pytest
from flask import Flask
from flask.testing import FlaskClient
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import create_access_token, get_password_hash
from app.main import create_app
from app.db.database import db
from app.models.base import Base
from app.models.order import Order
from app.models.product import Product
from app.models.user import User
from tests.factories import OrderFactory, ProductFactory, UserFactory


@pytest.fixture(autouse=True)
def mock_celery_tasks(mocker):
    mocker.patch("app.tasks.sync.index_product_to_es.delay")
    mocker.patch("app.tasks.sync.update_product_in_es.delay")
    mocker.patch("app.tasks.sync.delete_product_from_es.delay")
    mocker.patch("app.tasks.email.send_order_confirmation.delay")
    mocker.patch("app.tasks.media_processor.process_media_task.delay")
    mocker.patch("app.tasks.media.cleanup_orphaned_media_task.delay")


@pytest.fixture(scope="session")
def flask_app() -> Generator[Flask, None, None]:
    app = create_app()
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = settings.TEST_DATABASE_URI
    
    with app.app_context():
        yield app


@pytest.fixture(scope="session", autouse=True)
def setup_test_db(flask_app: Flask):
    with flask_app.app_context():
        db.drop_all()
        db.create_all()
        yield
        db.drop_all()


@pytest.fixture
def db_session(flask_app: Flask) -> Generator[Session, None, None]:
    with flask_app.app_context():
        # Start a SAVEPOINT transaction for each test
        db.session.begin_nested()
        yield db.session
        db.session.rollback()
        db.session.remove()


@pytest.fixture
def client(flask_app: Flask) -> Generator[FlaskClient, None, None]:
    with flask_app.test_client() as client:
        yield client


@pytest.fixture
def authorized_client(
    client: FlaskClient, test_user: User
) -> Generator[FlaskClient, None, None]:
    access_token = create_access_token(
        subject=str(test_user.id), expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    client.environ_base["HTTP_AUTHORIZATION"] = f"Bearer {access_token}"
    yield client


@pytest.fixture
def test_user(db_session: Session) -> User:
    user = UserFactory()
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def test_product(db_session: Session, test_user: User) -> Product:
    product = ProductFactory(seller_id=str(test_user.id))
    db_session.add(product)
    db_session.commit()
    return product


@pytest.fixture
def test_order(db_session: Session, test_user: User) -> Order:
    order = OrderFactory(buyer_id=str(test_user.id))
    db_session.add(order)
    db_session.commit()
    return order


@pytest.fixture
def test_user_with_password(db_session: Session) -> User:
    user = UserFactory(password=get_password_hash("oldpassword"))
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def other_user(db_session: Session) -> User:
    user = UserFactory()
    db_session.add(user)
    db_session.commit()
    return user
