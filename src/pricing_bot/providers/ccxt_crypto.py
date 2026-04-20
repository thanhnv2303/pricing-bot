from __future__ import annotations

from datetime import datetime, timezone

from pricing_bot.domain.pairs import PricePair
from pricing_bot.domain.quotes import PriceQuote
from pricing_bot.providers.base import PriceProvider


class CcxtCryptoProvider(PriceProvider):
    def __init__(self, exchanges: tuple[str, ...] = ("binance", "bitfinex", "kraken")) -> None:
        self.exchanges = exchanges
        self.name = "ccxt"

    async def supports(self, pair: PricePair) -> bool:
        return pair.quote_symbol in {"USDT", "USD"} or pair.base_symbol == "XAUT"

    async def fetch_quote(self, pair: PricePair) -> PriceQuote:
        try:
            import ccxt.async_support as ccxt
        except ImportError:
            return PriceQuote.unavailable(pair.normalized_symbol, self.name, "CCXT is not installed")
        for exchange_name in self.exchanges:
            exchange_cls = getattr(ccxt, exchange_name, None)
            if exchange_cls is None:
                continue
            exchange = exchange_cls({"enableRateLimit": True})
            try:
                markets = await exchange.load_markets()
                if pair.normalized_symbol not in markets:
                    continue
                ticker = await exchange.fetch_ticker(pair.normalized_symbol)
                price = ticker.get("last") or ticker.get("close")
                if price:
                    return PriceQuote.available(
                        pair.normalized_symbol,
                        price,
                        f"ccxt:{exchange_name}",
                        "last trade",
                        datetime.now(timezone.utc),
                    )
            finally:
                close = getattr(exchange, "close", None)
                if close is not None:
                    await close()
        return PriceQuote.unavailable(pair.normalized_symbol, self.name, "No configured exchange supports this pair")
