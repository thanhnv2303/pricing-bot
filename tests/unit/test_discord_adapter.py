from __future__ import annotations

from types import SimpleNamespace

from pricing_bot.platforms.discord_adapter import DiscordAdapter


def test_discord_message_normalization() -> None:
    message = SimpleNamespace(
        id=123,
        author=SimpleNamespace(id=7, display_name="Ada"),
        channel=SimpleNamespace(id=99),
        content="usd/vnd",
        guild=None,
    )
    inbound = DiscordAdapter.normalize_message(message)
    assert inbound.platform == "discord"
    assert inbound.text == "usd/vnd"
    assert inbound.channel_type == "direct"
