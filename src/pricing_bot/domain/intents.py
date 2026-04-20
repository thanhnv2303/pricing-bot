from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from pricing_bot.domain.pairs import PricePair


class IntentType(str, Enum):
    PRICE_LOOKUP = "price_lookup"
    GENERAL_CHAT = "general_chat"
    AMBIGUOUS = "ambiguous"
    UNSUPPORTED = "unsupported"


@dataclass(frozen=True, slots=True)
class DetectedIntent:
    intent_type: IntentType
    pair: PricePair | None = None
    raw_pair_text: str | None = None
    confidence: float = 1.0
    reason: str | None = None
