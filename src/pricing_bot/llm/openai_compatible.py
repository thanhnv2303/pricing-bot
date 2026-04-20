from __future__ import annotations

from typing import Any

from pricing_bot.config import Settings
from pricing_bot.llm.chat_client import ChatClient
from pricing_bot.llm.prompts import GENERAL_FALLBACK, SYSTEM_PROMPT


class OpenAICompatibleChatClient(ChatClient):
    def __init__(self, settings: Settings, client: Any | None = None) -> None:
        self.model = settings.openai_model or ""
        self.temperature = settings.openai_temperature
        self.client = client or build_openai_client(settings)

    async def reply(self, message: str) -> str:
        try:
            result = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": message},
                ],
                temperature=self.temperature,
            )
        except Exception:
            return GENERAL_FALLBACK
        content = result.choices[0].message.content if result.choices else None
        text = str(content or "").strip()
        if not text or _looks_like_upstream_error(text):
            return GENERAL_FALLBACK
        return text


def build_openai_client(settings: Settings) -> Any:
    try:
        from openai import AsyncOpenAI
    except ImportError as exc:
        raise RuntimeError("openai is required for live chat") from exc
    return AsyncOpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
        timeout=settings.openai_timeout_seconds,
    )


def _looks_like_upstream_error(text: str) -> bool:
    normalized = " ".join(text.lower().split())
    return (
        normalized in {"404 page not found", "not found"}
        or normalized.startswith(("404 ", "404:", "error 404", "<html"))
        or "function not found for account" in normalized
    )
