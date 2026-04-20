from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.parse import urlparse


def sqlite_path_from_url(database_url: str) -> Path:
    if database_url.startswith("sqlite+aiosqlite:///"):
        raw = database_url.removeprefix("sqlite+aiosqlite:///")
    elif database_url.startswith("sqlite:///"):
        raw = database_url.removeprefix("sqlite:///")
    else:
        parsed = urlparse(database_url)
        if parsed.scheme.startswith("sqlite"):
            raw = parsed.path
        else:
            raise ValueError("Only SQLite URLs are supported by the built-in repository")
    return Path(raw)


def create_async_engine(database_url: str) -> Any:
    try:
        from sqlalchemy.ext.asyncio import create_async_engine as sa_create_async_engine
    except ImportError as exc:
        raise RuntimeError("SQLAlchemy is required for create_async_engine") from exc
    return sa_create_async_engine(database_url)
