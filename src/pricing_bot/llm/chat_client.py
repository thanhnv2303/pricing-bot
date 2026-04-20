from __future__ import annotations

from abc import ABC, abstractmethod

from pricing_bot.llm.prompts import GENERAL_FALLBACK


class ChatClient(ABC):
    @abstractmethod
    async def reply(self, message: str) -> str:
        raise NotImplementedError


class StaticChatClient(ChatClient):
    def __init__(self, response: str = GENERAL_FALLBACK) -> None:
        self.response = response

    async def reply(self, message: str) -> str:
        return self.response
