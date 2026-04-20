from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

from pricing_bot.domain.pairs import PricePair
from pricing_bot.domain.quotes import PriceQuote
from pricing_bot.providers.base import PriceProvider


class ExchangeRateFiatProvider(PriceProvider):
    def __init__(self, base_url: str | None = None, api_key: str | None = None) -> None:
        self.name = "fiat"
        self.base_url = (base_url or "https://api.frankfurter.dev/v2/rates").rstrip("/")
        self.api_key = api_key

    async def supports(self, pair: PricePair) -> bool:
        return pair.quote_symbol == "VND" or pair.base_symbol in {"EUR", "USD"}

    async def fetch_quote(self, pair: PricePair) -> PriceQuote:
        if pair.base_symbol == pair.quote_symbol:
            return PriceQuote.available(pair.normalized_symbol, "1", self.name, "identity", datetime.now(timezone.utc))
        try:
            import httpx
        except ImportError:
            return PriceQuote.unavailable(pair.normalized_symbol, self.name, "HTTP client is not installed")
        async with httpx.AsyncClient(timeout=10) as client:
            response = await self._get_response(client, pair)
            response.raise_for_status()
            data = response.json()
        price = extract_rate(data, pair.quote_symbol)
        if not price:
            return PriceQuote.unavailable(pair.normalized_symbol, self.name, "Fiat pair is unavailable")
        return PriceQuote.available(pair.normalized_symbol, price, self.name, "reference rate", datetime.now(timezone.utc))

    async def _get_response(self, client: Any, pair: PricePair) -> Any:
        if self._uses_frankfurter_v2():
            return await client.get(
                self.base_url,
                params={"base": pair.base_symbol, "quotes": pair.quote_symbol},
            )
        if not self.api_key:
            raise RuntimeError("Fiat provider API key is missing")
        return await client.get(f"{self.base_url}/{self.api_key}/latest/{pair.base_symbol}")

    def _uses_frankfurter_v2(self) -> bool:
        return "frankfurter.dev" in self.base_url or self.base_url.endswith("/v2/rates")


def extract_rate(data: object, quote_symbol: str) -> Decimal | str | float | None:
    if isinstance(data, list):
        for item in data:
            if isinstance(item, dict) and item.get("quote") == quote_symbol:
                rate = item.get("rate")
                return rate if isinstance(rate, (Decimal, str, float, int)) else None
        return None
    if isinstance(data, dict):
        rates = data.get("conversion_rates")
        if isinstance(rates, dict):
            rate = rates.get(quote_symbol)
            return rate if isinstance(rate, (Decimal, str, float, int)) else None
    return None
