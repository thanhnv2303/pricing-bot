from __future__ import annotations

from pricing_bot.application.bot_commands import command_pair_text, parse_bot_command
from pricing_bot.application.intent_service import IntentService
from pricing_bot.application.price_service import PriceService
from pricing_bot.application.response_service import ResponseService
from pricing_bot.application.watchlist_service import DEFAULT_REPORT_TIME, DEFAULT_REPORT_TZ, WatchlistService
from pricing_bot.domain.intents import DetectedIntent, IntentType
from pricing_bot.domain.messages import BotMessage, InboundMessage
from pricing_bot.llm.chat_client import ChatClient
from pricing_bot.storage.repositories import SQLiteRepository


class ConversationService:
    def __init__(
        self,
        intent_service: IntentService,
        price_service: PriceService,
        response_service: ResponseService,
        repository: SQLiteRepository | None = None,
        chat_client: ChatClient | None = None,
        watchlist_service: WatchlistService | None = None,
    ) -> None:
        self.intent_service = intent_service
        self.price_service = price_service
        self.response_service = response_service
        self.repository = repository
        self.chat_client = chat_client
        self.watchlist_service = watchlist_service

    async def handle(self, message: InboundMessage) -> BotMessage:
        if self.repository is not None:
            previous = await self.repository.get_response(message.correlation_id)
            if previous is not None:
                return previous
        if is_help_command(message.text):
            response = self.response_service.help(message)
            if self.repository is not None:
                await self.repository.save_message(message, "help")
                await self.repository.save_response(response)
            return response
        command_response = await self._handle_command(message)
        if command_response is not None:
            if self.repository is not None:
                await self.repository.save_message(message, command_response.response_type)
                await self.repository.save_response(command_response)
            return command_response
        intent = await self.intent_service.detect(message.text)
        if self.repository is not None:
            await self.repository.save_message(message, intent.intent_type.value)
        try:
            response = await self._respond(message, intent)
        except Exception:
            response = self.response_service.safe_error(message)
        if self.repository is not None:
            await self.repository.save_response(response)
        return response

    async def _respond(self, message: InboundMessage, intent: DetectedIntent) -> BotMessage:
        if intent.intent_type == IntentType.PRICE_LOOKUP and intent.pair is not None:
            quote = await self.price_service.lookup(intent.pair)
            return self.response_service.price(message, quote)
        if intent.intent_type in {IntentType.AMBIGUOUS, IntentType.UNSUPPORTED}:
            return self.response_service.clarification(message, intent.raw_pair_text)
        if self.chat_client is not None:
            reply = await self.chat_client.reply(message.text)
            return self.response_service.general_chat(message, reply)
        return self.response_service.general_chat(message, "I can help with prices like ETH/USDT or USD/VND.")

    async def _handle_command(self, message: InboundMessage) -> BotMessage | None:
        command = parse_bot_command(message.text)
        if command is None or self.watchlist_service is None:
            return None
        service = self.watchlist_service
        if command.name == "/watch":
            return await self._handle_watch_command(message, command.args, service)
        if command.name == "/report":
            return await self._handle_report_command(message, command.args, service)
        if command.name == "/price":
            return None
        return None

    async def _handle_watch_command(
        self,
        message: InboundMessage,
        args: tuple[str, ...],
        service: WatchlistService,
    ) -> BotMessage:
        action = args[0].lower() if args else "list"
        if action == "list":
            pairs = await service.list_pairs()
            names = ", ".join(pair.normalized_symbol for pair in pairs) or "none"
            return self.response_service.command(message, f"Watched pairs: {names}")
        pair_text = command_pair_text(args)
        if action == "add" and pair_text:
            pair = await service.add_pair(pair_text)
            text = f"Added {pair.normalized_symbol} to hourly watchlist." if pair else "Could not parse that pair."
            return self.response_service.command(message, text)
        if action in {"remove", "rm"} and pair_text:
            pair = await service.remove_pair(pair_text)
            text = f"Removed {pair.normalized_symbol} from hourly watchlist." if pair else "That pair was not watched."
            return self.response_service.command(message, text)
        return self.response_service.command(message, "Use /watch add <pair>, /watch remove <pair>, or /watch list.")

    async def _handle_report_command(
        self,
        message: InboundMessage,
        args: tuple[str, ...],
        service: WatchlistService,
    ) -> BotMessage:
        action = args[0].lower() if args else "help"
        if action == "here":
            await service.configure_report(
                message.platform_channel_id,
                str(message.platform),
                DEFAULT_REPORT_TIME,
                DEFAULT_REPORT_TZ,
            )
            return self.response_service.command(message, "Daily report enabled here at 07:00 Europe/Rome.")
        if action == "time" and len(args) >= 2:
            timezone = args[2] if len(args) >= 3 else DEFAULT_REPORT_TZ
            try:
                await service.configure_report(
                    message.platform_channel_id,
                    str(message.platform),
                    args[1],
                    timezone,
                )
            except ValueError as exc:
                return self.response_service.command(message, str(exc))
            return self.response_service.command(message, f"Daily report time set to {args[1]} {timezone}.")
        if action == "now":
            return self.response_service.command(message, await service.daily_report())
        return self.response_service.command(message, "Use /report here, /report time HH:MM [Timezone], or /report now.")


def is_help_command(text: str) -> bool:
    command = text.strip().split(maxsplit=1)[0].lower()
    return command in {"/help", "/help@pricing_bot", "/commands"}
