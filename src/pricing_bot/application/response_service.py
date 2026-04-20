from __future__ import annotations

from pricing_bot.domain.messages import BotMessage, InboundMessage
from pricing_bot.domain.pairs import PricePair
from pricing_bot.domain.quotes import PriceQuote, QuoteStatus


class ResponseService:
    def help(self, message: InboundMessage) -> BotMessage:
        text = "\n".join(
            [
                "Available commands:",
                "/help - show this help message",
                "/price <pair> - check an exchange pair, e.g. /price ETH/USDT",
                "/watch add <pair> - add a pair to the hourly watched list",
                "/watch remove <pair> - remove a pair from the watched list",
                "/watch list - show watched pairs",
                "/report here - send the daily report to this chat",
                "/report time HH:MM [Timezone] - set report time, default Europe/Rome",
                "/report now - send the latest daily report now",
                "<pair> - check a pair directly, e.g. usd/vnd or eth usdt",
                "Normal chat - ask a regular question and I will answer with the LLM",
            ]
        )
        return BotMessage("help", text, message.correlation_id, message.platform_message_id)

    def price(self, message: InboundMessage, quote: PriceQuote) -> BotMessage:
        if quote.status != QuoteStatus.AVAILABLE or quote.price is None:
            return self.unavailable(message, quote)
        context = f" Source: {quote.provider_name} {quote.quote_context}." if quote.quote_context else ""
        return BotMessage(
            "price",
            f"{quote.normalized_symbol} is {quote.price} {quote.normalized_symbol.split('/')[-1]}.{context}",
            message.correlation_id,
            message.platform_message_id,
        )

    def unavailable(self, message: InboundMessage, quote: PriceQuote) -> BotMessage:
        reason = f" Reason: {quote.reason}." if quote.reason else ""
        return BotMessage(
            "unavailable",
            f"{quote.normalized_symbol} price is unavailable right now.{reason}",
            message.correlation_id,
            message.platform_message_id,
        )

    def clarification(self, message: InboundMessage, raw_pair: str | None = None) -> BotMessage:
        suffix = f" I could not identify `{raw_pair}` clearly." if raw_pair else ""
        return BotMessage(
            "clarification",
            f"Please send a clearer pair symbol such as ETH/USDT or USD/VND.{suffix}",
            message.correlation_id,
            message.platform_message_id,
        )

    def general_chat(self, message: InboundMessage, text: str) -> BotMessage:
        return BotMessage("general_chat", text, message.correlation_id, message.platform_message_id)

    def safe_error(self, message: InboundMessage) -> BotMessage:
        return BotMessage(
            "error",
            "I could not process that request safely. Please try again.",
            message.correlation_id,
            message.platform_message_id,
        )

    def unsupported(self, message: InboundMessage, pair: PricePair) -> BotMessage:
        return BotMessage(
            "clarification",
            f"I do not have a reliable price source for {pair.normalized_symbol}. Try another pair symbol.",
            message.correlation_id,
            message.platform_message_id,
        )

    def command(self, message: InboundMessage, text: str) -> BotMessage:
        return BotMessage("command", text, message.correlation_id, message.platform_message_id)
