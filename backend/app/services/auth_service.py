import uuid
import bcrypt
from .cache_service import CacheService

MAX_PASSWORD_BYTES = 72


class AuthService:
    def __init__(self, cache: CacheService):
        self.cache = cache

    def _encode_password(self, password: str) -> bytes:
        return password.encode("utf-8")[:MAX_PASSWORD_BYTES]

    def hash_password(self, password: str) -> str:
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(self._encode_password(password), salt).decode("utf-8")

    def verify_password(self, plain: str, hashed: str) -> bool:
        return bcrypt.checkpw(
            self._encode_password(plain),
            hashed.encode("utf-8")
        )

    async def create_session(self, user_id: str, ttl_seconds: int = 3600) -> str:
        session_id = str(uuid.uuid4())
        await self.cache.set(
            f"session:{session_id}",
            {"user_id": user_id},
            ttl=ttl_seconds
        )
        return session_id

    async def get_session(self, session_id: str) -> dict | None:
        return await self.cache.get(f"session:{session_id}")

    async def destroy_session(self, session_id: str):
        await self.cache.delete(f"session:{session_id}")