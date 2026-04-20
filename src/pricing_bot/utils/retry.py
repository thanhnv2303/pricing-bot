from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar

T = TypeVar("T")


async def retry_async(factory: Callable[[], Awaitable[T]], attempts: int = 3, delay_seconds: float = 0.1) -> T:
    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            return await factory()
        except Exception as exc:
            last_error = exc
            if attempt + 1 < attempts:
                await asyncio.sleep(delay_seconds)
    assert last_error is not None
    raise last_error
