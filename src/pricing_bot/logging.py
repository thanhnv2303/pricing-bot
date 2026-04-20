from __future__ import annotations

import logging
from collections.abc import Iterable

SECRET_WORDS = ("token", "key", "secret", "password", "authorization")


class SecretRedactionFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        message = record.getMessage()
        for word in SECRET_WORDS:
            message = _redact_word_value(message, word)
        record.msg = message
        record.args = ()
        return True


def _redact_word_value(message: str, word: str) -> str:
    lowered = message.lower()
    idx = lowered.find(word)
    if idx == -1:
        return message
    parts = message.split()
    redacted: list[str] = []
    for part in parts:
        low = part.lower()
        if word in low and ("=" in part or ":" in part):
            sep = "=" if "=" in part else ":"
            key = part.split(sep, 1)[0]
            redacted.append(f"{key}{sep}[REDACTED]")
        else:
            redacted.append(part)
    return " ".join(redacted)


def configure_logging(level: str = "INFO", extra_loggers: Iterable[str] = ()) -> None:
    handler = logging.StreamHandler()
    handler.addFilter(SecretRedactionFilter())
    handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level.upper())
    for name in extra_loggers:
        logging.getLogger(name).setLevel(level.upper())
