from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class BotCommand:
    name: str
    args: tuple[str, ...]


def parse_bot_command(text: str) -> BotCommand | None:
    stripped = text.strip()
    if not stripped.startswith("/"):
        return None
    parts = stripped.split()
    command = parts[0].split("@", 1)[0].lower()
    return BotCommand(command, tuple(parts[1:]))


def command_pair_text(args: tuple[str, ...]) -> str | None:
    if not args:
        return None
    if args[0].lower() in {"add", "remove", "rm"}:
        return " ".join(args[1:]) or None
    return " ".join(args)
