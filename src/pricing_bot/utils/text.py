from __future__ import annotations

import re


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())


def contains_price_language(text: str) -> bool:
    lowered = text.lower()
    return any(word in lowered for word in ("price", "rate", "how much", "what is", "today"))
