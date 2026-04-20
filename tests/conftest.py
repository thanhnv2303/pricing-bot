from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pricing_bot.config import Settings  # noqa: E402
from pricing_bot.storage.repositories import SQLiteRepository  # noqa: E402


@pytest.fixture
def test_settings(tmp_path: Path) -> Settings:
    return Settings(
        telegram_bot_token="telegram-token",
        discord_bot_token="discord-token",
        openai_api_key="openai-key",
        openai_model="test-model",
        database_url=f"sqlite:///{tmp_path / 'test.db'}",
        enable_telegram=True,
        enable_discord=True,
        fiat_provider_api_key="fiat-key",
    )


@pytest.fixture
def repository(tmp_path: Path) -> SQLiteRepository:
    repo = SQLiteRepository(tmp_path / "test.db")
    import asyncio

    asyncio.run(repo.initialize())
    return repo


@pytest.fixture(autouse=True)
def clear_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in list(os.environ):
        if key.startswith(("TELEGRAM_", "DISCORD_", "OPENAI_", "DATABASE_", "ENABLE_")):
            monkeypatch.delenv(key, raising=False)
