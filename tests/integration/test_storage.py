from __future__ import annotations

import asyncio

from pricing_bot.domain.messages import BotMessage, InboundMessage
from pricing_bot.domain.pairs import make_pair
from pricing_bot.domain.quotes import PriceQuote


def test_repository_persists_message_pair_quote_and_response(repository) -> None:
    async def run() -> None:
        message = InboundMessage.dev("eth usdt")
        assert await repository.save_message(message, "price_lookup") is True
        await repository.save_pair(make_pair("ETH", "USDT"))
        await repository.save_quote(PriceQuote.available("ETH/USDT", "1", "fake", "last"))
        await repository.save_response(BotMessage("price", "ETH/USDT is 1", message.correlation_id))
        stored = await repository.get_response(message.correlation_id)
        assert stored is not None
        assert stored.text == "ETH/USDT is 1"

    asyncio.run(run())
