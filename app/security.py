from __future__ import annotations

import time
from collections import defaultdict, deque
from fastapi import Header, HTTPException, status


class RateLimiter:
    def __init__(self, limit_per_minute: int) -> None:
        self.limit_per_minute = limit_per_minute
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, api_key: str) -> None:
        now = time.time()
        window_start = now - 60
        queue = self._hits[api_key]
        while queue and queue[0] < window_start:
            queue.popleft()
        if len(queue) >= self.limit_per_minute:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Max 5 requests/min per API key.",
            )
        queue.append(now)


def validate_api_key(
    x_api_key: str | None,
    allowed_keys: set[str],
) -> str:
    if not x_api_key:
        raise HTTPException(status_code=401, detail="Missing X-API-Key header")
    if x_api_key not in allowed_keys:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return x_api_key


async def extract_api_key(x_api_key: str | None = Header(default=None)) -> str | None:
    return x_api_key
