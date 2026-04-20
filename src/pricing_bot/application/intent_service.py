from __future__ import annotations

from pricing_bot.domain.intents import DetectedIntent, IntentType
from pricing_bot.domain.pairs import parse_pair
from pricing_bot.utils.text import contains_price_language, normalize_text


class IntentService:
    async def detect(self, text: str) -> DetectedIntent:
        normalized = normalize_text(text)
        pair = parse_pair(normalized)
        if pair is not None:
            return DetectedIntent(IntentType.PRICE_LOOKUP, pair, pair.normalized_symbol, 0.95)
        if _looks_like_bad_pair(normalized):
            return DetectedIntent(IntentType.AMBIGUOUS, raw_pair_text=normalized, confidence=0.5)
        return DetectedIntent(IntentType.GENERAL_CHAT, confidence=0.8 if not contains_price_language(text) else 0.5)


def _looks_like_bad_pair(text: str) -> bool:
    lowered = text.lower()
    return "/" in lowered or any(word in lowered for word in ("price", "rate", "pair"))
