import time
from typing import Any, Optional

CACHE: dict[str, tuple[Any, float]] = {}
TTL = 60 * 8  # 8 minutes (safe for scraping)

def get_cache(key: str) -> Optional[Any]:
    v = CACHE.get(key)
    if not v:
        return None
    data, ts = v
    if time.time() - ts > TTL:
        CACHE.pop(key, None)
        return None
    return data

def set_cache(key: str, data: Any):
    CACHE[key] = (data, time.time())
