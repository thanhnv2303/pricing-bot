from __future__ import annotations

import pytest

from pricing_bot.config import ConfigError, Settings


def test_settings_validate_required_tokens() -> None:
    with pytest.raises(ConfigError):
        Settings(openai_api_key="k", openai_model="m", telegram_bot_token=None).validate()


def test_settings_validate_adapter_toggles() -> None:
    with pytest.raises(ConfigError):
        Settings(enable_telegram=False, enable_discord=False, openai_api_key="k", openai_model="m").validate()


def test_settings_accepts_sqlite_url() -> None:
    settings = Settings(
        telegram_bot_token="t",
        discord_bot_token="d",
        openai_api_key="k",
        openai_model="m",
        database_url="sqlite:///./data/test.db",
    ).validate()
    assert settings.database_url.startswith("sqlite")
