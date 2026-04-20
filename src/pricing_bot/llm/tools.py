from __future__ import annotations

from pricing_bot.application.price_service import PriceService
from pricing_bot.domain.pairs import parse_pair


async def lookup_price_tool(text: str, price_service: PriceService) -> str:
    pair = parse_pair(text)
    if pair is None:
        return "Please provide a clearer pair symbol."
    quote = await price_service.lookup(pair)
    if quote.price is None:
        return f"{pair.normalized_symbol} is unavailable."
    return f"{pair.normalized_symbol} is {quote.price}."
