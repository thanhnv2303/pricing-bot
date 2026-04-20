from __future__ import annotations

import asyncio

from pricing_bot.application.intent_service import IntentService
from pricing_bot.domain.intents import IntentType


def test_conversational_price_intent() -> None:
    async def run() -> None:
        intent = await IntentService().detect("what is ETH USDT today?")
        assert intent.intent_type == IntentType.PRICE_LOOKUP
        assert intent.pair is not None
        assert intent.pair.normalized_symbol == "ETH/USDT"

    asyncio.run(run())
