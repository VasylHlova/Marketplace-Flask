from redis import Redis


class TokenRepository:
    def __init__(self, redis_client: Redis) -> None:
        self._redis = redis_client

    def save_token(self, key: str, ttl_seconds: int, value: str = "active") -> None:
        self._redis.setex(name=key, time=ttl_seconds, value=value)

    def get_token(self, key: str) -> str | None:
        value = self._redis.get(key)
        if isinstance(value, bytes):
            return value.decode()
        return value

    def delete_token(self, key: str) -> None:
        self._redis.delete(key)
