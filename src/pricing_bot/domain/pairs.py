from __future__ import annotations

import re
from dataclasses import dataclass

DEFAULT_PAIR_SYMBOLS = ("EUR/VND", "USD/VND", "EUR/USDT", "BNB/USDT", "ETH/USDT", "XAUT/USDT")
SYMBOL_ALIASES = {"URO": "EUR", "EURO": "EUR"}
SEPARATED_PAIR_RE = re.compile(r"\b([a-zA-Z]{2,8})\s*(?:/|-)\s*([a-zA-Z]{2,8})\b")
SPACE_PAIR_RE = re.compile(r"\b([a-zA-Z]{2,8})\s+([a-zA-Z]{2,8})\b")
QUOTE_SYMBOLS = ("USDT", "VND", "USD", "EUR", "BTC", "ETH")


class PairError(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class PricePair:
    base_symbol: str
    quote_symbol: str
    is_default: bool = False
    enabled: bool = True

    @property
    def normalized_symbol(self) -> str:
        return f"{self.base_symbol}/{self.quote_symbol}"


def normalize_symbol(symbol: str) -> str:
    normalized = re.sub(r"[^a-zA-Z]", "", symbol).upper()
    return SYMBOL_ALIASES.get(normalized, normalized)


def make_pair(base: str, quote: str) -> PricePair:
    base_symbol = normalize_symbol(base)
    quote_symbol = normalize_symbol(quote)
    if not base_symbol or not quote_symbol:
        raise PairError("Pair symbols must be non-empty")
    pair = PricePair(base_symbol, quote_symbol)
    return PricePair(base_symbol, quote_symbol, pair.normalized_symbol in DEFAULT_PAIR_SYMBOLS)


def parse_pair(text: str, allow_compact: bool = True) -> PricePair | None:
    cleaned = text.strip()
    if allow_compact and re.fullmatch(r"[a-zA-Z]{4,12}", cleaned):
        compact = re.sub(r"[^a-zA-Z]", "", cleaned).upper()
        for quote in sorted(QUOTE_SYMBOLS, key=len, reverse=True):
            if compact.endswith(quote) and len(compact) > len(quote):
                base = compact[: -len(quote)]
                if 2 <= len(base) <= 8:
                    return make_pair(base, quote)
    for match in SEPARATED_PAIR_RE.finditer(cleaned):
        base, quote = match.groups()
        try:
            return make_pair(base, quote)
        except PairError:
            continue
    for match in SPACE_PAIR_RE.finditer(cleaned):
        base, quote = match.groups()
        if normalize_symbol(quote) not in QUOTE_SYMBOLS:
            continue
        return make_pair(base, quote)
    return None


def is_default_pair(pair: PricePair) -> bool:
    return pair.normalized_symbol in DEFAULT_PAIR_SYMBOLS


def default_pairs() -> list[PricePair]:
    return [make_pair(*symbol.split("/", 1)) for symbol in DEFAULT_PAIR_SYMBOLS]
