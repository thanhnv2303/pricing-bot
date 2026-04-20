from __future__ import annotations

from types import SimpleNamespace

from pricing_bot.platforms.telegram_adapter import TelegramAdapter


def test_telegram_update_normalization() -> None:
    update = SimpleNamespace(
        message=SimpleNamespace(
            message_id=123,
            from_user=SimpleNamespace(id=7, full_name="Ada"),
            chat_id=99,
            text="eth usdt",
            chat=SimpleNamespace(type="private"),
        )
    )
    inbound = TelegramAdapter.normalize_update(update)
    assert inbound.platform == "telegram"
    assert inbound.text == "eth usdt"
    assert inbound.platform_user_id == "7"


def test_telegram_group_command_text_normalization() -> None:
    update = SimpleNamespace(
        message=SimpleNamespace(
            message_id=321,
            from_user=SimpleNamespace(id=8, full_name="Grace"),
            chat_id=-99,
            text="/price eth/usdt",
            chat=SimpleNamespace(type="group"),
        ),
        channel_post=None,
    )
    inbound = TelegramAdapter.normalize_update(update)
    assert inbound.channel_type == "group"
    assert inbound.text == "/price eth/usdt"


def test_telegram_channel_post_normalization() -> None:
    update = SimpleNamespace(
        message=None,
        channel_post=SimpleNamespace(
            message_id=456,
            from_user=None,
            sender_chat=SimpleNamespace(id=-100123, title="Rates Channel"),
            chat_id=-100123,
            text="uro/vnd",
            chat=SimpleNamespace(type="channel"),
        ),
    )
    inbound = TelegramAdapter.normalize_update(update)
    assert inbound.platform == "telegram"
    assert inbound.channel_type == "channel"
    assert inbound.display_name == "Rates Channel"
    assert inbound.text == "uro/vnd"
