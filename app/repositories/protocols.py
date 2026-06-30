from typing import Any, Protocol, runtime_checkable

from app.models.chat import ChatMessage, ChatRoom
from app.models.order import Order, OrderItem
from app.models.product import Product
from app.models.user import User
from app.repositories.base import CRUDRepositoryProtocol


@runtime_checkable
class UserRepositoryProtocol(CRUDRepositoryProtocol[User], Protocol):
    def get_by_email(self, email: str) -> User | None: ...
    def get_all_sellers(self, limit: int, offset: int) -> tuple[list[User], int]: ...


@runtime_checkable
class ProductRepositoryProtocol(CRUDRepositoryProtocol[Product], Protocol):
    def get_all_by_seller(
        self, seller_id: str, limit: int, offset: int
    ) -> tuple[list[Product], int]: ...

    def get_by_ids(self, limit: int, offset: int, ids: list[str]) -> tuple[list[Product], int]: ...

    def get_all_filtered_by_price(
        self, limit: int, offset: int, filters: list[Any]
    ) -> tuple[list[Product], int]: ...
    def decrement_stock(self, product_id: str, quantity: int) -> bool: ...
    def increment_stock(self, product_id: str, quantity: int) -> bool: ...


@runtime_checkable
class OrderRepositoryProtocol(CRUDRepositoryProtocol[Order], Protocol):
    def get_all_by_buyer(self, buyer_id: str, limit: int, offset: int) -> tuple[list[Order], int]: ...


@runtime_checkable
class OrderItemRepositoryProtocol(CRUDRepositoryProtocol[OrderItem], Protocol):
    def get_all_by_order(
        self, order_id: str, limit: int, offset: int
    ) -> tuple[list[OrderItem], int]: ...
    def get_all_by_order_unpaginated(self, order_id: str) -> list[OrderItem]: ...
    def get_seller_summary(self, seller_id: str) -> dict[str, Any]: ...


@runtime_checkable
class ChatRoomRepositoryProtocol(CRUDRepositoryProtocol[ChatRoom], Protocol):
    def get_all_by_buyer(
        self, buyer_id: str, limit: int, offset: int
    ) -> tuple[list[ChatRoom], int]: ...

    def get_all_by_seller(
        self, seller_id: str, limit: int, offset: int
    ) -> tuple[list[ChatRoom], int]: ...
    def get_by_users(self, buyer_id: str, seller_id: str) -> ChatRoom | None: ...


@runtime_checkable
class ChatMessageRepositoryProtocol(CRUDRepositoryProtocol[ChatMessage], Protocol):
    def get_all_by_room(
        self, room_id: str, limit: int, offset: int
    ) -> tuple[list[ChatMessage], int]: ...
