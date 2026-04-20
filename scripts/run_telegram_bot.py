#!/usr/bin/env python3
from __future__ import annotations

import argparse
import asyncio
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pricing_bot.config import ConfigError, Settings  # noqa: E402
from pricing_bot.main import build_live_conversation  # noqa: E402
from pricing_bot.platforms.telegram_adapter import TelegramAdapter  # noqa: E402


def telegram_settings(dotenv_path: str = ".env") -> Settings:
    os.environ.setdefault("ENABLE_TELEGRAM", "true")
    os.environ.setdefault("ENABLE_DISCORD", "false")
    os.environ.setdefault("DATABASE_URL", "sqlite:///./data/pricing_bot.db")
    os.environ.setdefault("FIAT_PROVIDER_BASE_URL", "https://api.frankfurter.dev/v2/rates")
    return Settings.from_env(dotenv_path)


def print_startup_guidance() -> None:
    print("Starting Telegram pricing bot.")
    print("Group setup: add the bot to the Telegram group.")
    print("To hear every group message, disable BotFather privacy mode with /setprivacy.")
    print("Channel setup: add the bot as an admin so it can receive channel posts and reply.")
    print("The bot answers exchange pairs such as 'usd/vnd' and normal chat via the LLM.")
    print("Press Ctrl+C to stop.")


async def run(dotenv_path: str = ".env", check_config: bool = False) -> int:
    try:
        settings = telegram_settings(dotenv_path)
    except ConfigError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2
    if check_config:
        print("Telegram bot configuration is valid.")
        return 0
    print_startup_guidance()
    service = await build_live_conversation(settings)
    await TelegramAdapter(settings, service).start()
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Telegram pricing bot continuously.")
    parser.add_argument("--env-file", default=".env", help="Path to .env file")
    parser.add_argument("--check-config", action="store_true", help="Validate configuration and exit")
    args = parser.parse_args()
    raise SystemExit(asyncio.run(run(args.env_file, args.check_config)))


if __name__ == "__main__":
    main()
