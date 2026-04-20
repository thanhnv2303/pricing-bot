from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


class ConfigError(ValueError):
    """Raised when required runtime configuration is invalid."""


def _load_dotenv(path: str | Path = ".env") -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    load_dotenv(path, override=False)


def _bool(value: str | bool | None, default: bool) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ConfigError(f"Invalid boolean value: {value}")


def _int(value: str | int | None, default: int) -> int:
    if value is None:
        return default
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise ConfigError(f"Invalid integer value: {value}") from exc
    if parsed < 0:
        raise ConfigError("Integer settings must be non-negative")
    return parsed


@dataclass(slots=True)
class Settings:
    telegram_bot_token: str | None = None
    discord_bot_token: str | None = None
    openai_api_key: str | None = None
    openai_base_url: str | None = None
    openai_model: str | None = None
    openai_temperature: float = 0.2
    openai_timeout_seconds: int = 20
    database_url: str = "sqlite+aiosqlite:///./data/pricing_bot.db"
    enable_telegram: bool = True
    enable_discord: bool = True
    price_cache_ttl_seconds: int = 30
    default_crypto_exchanges: tuple[str, ...] = ("binance", "bitfinex", "kraken")
    fiat_provider_base_url: str | None = "https://api.frankfurter.dev/v2/rates"
    fiat_provider_api_key: str | None = None
    log_level: str = "INFO"
    general_chat_enabled: bool = True
    errors: list[str] = field(default_factory=list)

    @classmethod
    def from_env(cls, dotenv_path: str | Path = ".env") -> Settings:
        _load_dotenv(dotenv_path)
        exchanges = os.getenv("DEFAULT_CRYPTO_EXCHANGES", "binance,bitfinex,kraken")
        try:
            temperature = float(os.getenv("OPENAI_TEMPERATURE", "0.2"))
        except ValueError as exc:
            raise ConfigError("OPENAI_TEMPERATURE must be a float") from exc
        return cls(
            telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN"),
            discord_bot_token=os.getenv("DISCORD_BOT_TOKEN"),
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            openai_base_url=os.getenv("OPENAI_BASE_URL"),
            openai_model=os.getenv("OPENAI_MODEL"),
            openai_temperature=temperature,
            openai_timeout_seconds=_int(os.getenv("OPENAI_TIMEOUT_SECONDS"), 20),
            database_url=os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./data/pricing_bot.db"),
            enable_telegram=_bool(os.getenv("ENABLE_TELEGRAM"), True),
            enable_discord=_bool(os.getenv("ENABLE_DISCORD"), True),
            price_cache_ttl_seconds=_int(os.getenv("PRICE_CACHE_TTL_SECONDS"), 30),
            default_crypto_exchanges=tuple(x.strip() for x in exchanges.split(",") if x.strip()),
            fiat_provider_base_url=os.getenv(
                "FIAT_PROVIDER_BASE_URL",
                "https://api.frankfurter.dev/v2/rates",
            ),
            fiat_provider_api_key=os.getenv("FIAT_PROVIDER_API_KEY"),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        ).validate()

    def validate(self) -> Settings:
        errors: list[str] = []
        if not self.enable_telegram and not self.enable_discord:
            errors.append("At least one chat adapter must be enabled")
        if self.enable_telegram and not self.telegram_bot_token:
            errors.append("TELEGRAM_BOT_TOKEN is required when Telegram is enabled")
        if self.enable_discord and not self.discord_bot_token:
            errors.append("DISCORD_BOT_TOKEN is required when Discord is enabled")
        if self.general_chat_enabled and not self.openai_api_key:
            errors.append("OPENAI_API_KEY is required when general chat is enabled")
        if self.general_chat_enabled and not self.openai_model:
            errors.append("OPENAI_MODEL is required when general chat is enabled")
        if "://" not in self.database_url:
            errors.append("DATABASE_URL must be a SQLAlchemy-style URL")
        if self.price_cache_ttl_seconds < 0:
            errors.append("PRICE_CACHE_TTL_SECONDS must be non-negative")
        self.errors = errors
        if errors:
            raise ConfigError("; ".join(errors))
        return self


def safe_settings_summary(settings: Settings) -> dict[str, object]:
    return {
        "telegram_enabled": settings.enable_telegram,
        "discord_enabled": settings.enable_discord,
        "openai_base_url": settings.openai_base_url,
        "openai_model": settings.openai_model,
        "database_url": settings.database_url.split("@")[-1],
        "cache_ttl_seconds": settings.price_cache_ttl_seconds,
        "log_level": settings.log_level,
    }
