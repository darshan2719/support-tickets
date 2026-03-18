import time
from typing import Optional

_store = {}


class CacheService:
    async def get(self, key: str) -> Optional[dict]:
        entry = _store.get(key)
        if not entry:
            return None
        value, expires_at = entry
        if time.time() > expires_at:
            del _store[key]
            return None
        return value

    async def set(self, key: str, value: dict, ttl: int = 300):
        _store[key] = (value, time.time() + ttl)

    async def delete(self, key: str):
        _store.pop(key, None)

    async def delete_pattern(self, pattern: str):
        prefix = pattern.replace("*", "")
        keys_to_delete = [k for k in list(_store.keys()) if k.startswith(prefix)]
        for k in keys_to_delete:
            _store.pop(k, None)