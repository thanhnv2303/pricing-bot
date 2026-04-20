from __future__ import annotations

import asyncio

from pricing_bot.application.intent_service import IntentService
from pricing_bot.domain.intents import IntentType
from pricing_bot.domain.pairs import parse_pair


def test_non_default_pair_parses() -> None:
    pair = parse_pair("sol/usdt")
    assert pair is not None
    assert pair.normalized_symbol == "SOL/USDT"
    assert pair.is_default is False


def test_ambiguous_pair_request() -> None:
    async def run() -> None:
        intent = await IntentService().detect("price for ???/usdt")
        assert intent.intent_type == IntentType.AMBIGUOUS

    asyncio.run(run())
