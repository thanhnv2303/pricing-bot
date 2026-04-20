from __future__ import annotations

try:
    from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, String, Text
    from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
except ImportError:
    DeclarativeBase = object  # type: ignore[misc,assignment]


class Base(DeclarativeBase):
    pass


if DeclarativeBase is not object:

    class ChatUser(Base):
        __tablename__ = "chat_users"
        id: Mapped[int] = mapped_column(Integer, primary_key=True)
        platform: Mapped[str] = mapped_column(String(32), index=True)
        platform_user_id: Mapped[str] = mapped_column(String(128), index=True)
        display_name: Mapped[str] = mapped_column(String(255))
        created_at: Mapped[str] = mapped_column(DateTime)
        last_seen_at: Mapped[str] = mapped_column(DateTime)

    class ChatChannel(Base):
        __tablename__ = "chat_channels"
        id: Mapped[int] = mapped_column(Integer, primary_key=True)
        platform: Mapped[str] = mapped_column(String(32), index=True)
        platform_channel_id: Mapped[str] = mapped_column(String(128), index=True)
        channel_type: Mapped[str] = mapped_column(String(64))
        created_at: Mapped[str] = mapped_column(DateTime)
        last_seen_at: Mapped[str] = mapped_column(DateTime)

    class ConversationMessage(Base):
        __tablename__ = "conversation_messages"
        id: Mapped[int] = mapped_column(Integer, primary_key=True)
        platform: Mapped[str] = mapped_column(String(32))
        platform_message_id: Mapped[str] = mapped_column(String(128))
        text: Mapped[str] = mapped_column(Text)
        detected_intent: Mapped[str] = mapped_column(String(64))
        correlation_id: Mapped[str] = mapped_column(String(255), index=True)

    class PricePairModel(Base):
        __tablename__ = "price_pairs"
        id: Mapped[int] = mapped_column(Integer, primary_key=True)
        base_symbol: Mapped[str] = mapped_column(String(16))
        quote_symbol: Mapped[str] = mapped_column(String(16))
        normalized_symbol: Mapped[str] = mapped_column(String(32), unique=True)
        is_default: Mapped[bool] = mapped_column(Boolean, default=False)
        enabled: Mapped[bool] = mapped_column(Boolean, default=True)

    class PriceQuoteModel(Base):
        __tablename__ = "price_quotes"
        id: Mapped[int] = mapped_column(Integer, primary_key=True)
        price_pair_id: Mapped[int] = mapped_column(ForeignKey("price_pairs.id"))
        provider_name: Mapped[str] = mapped_column(String(128))
        price: Mapped[str | None] = mapped_column(Numeric, nullable=True)
        quote_context: Mapped[str | None] = mapped_column(String(255), nullable=True)
        status: Mapped[str] = mapped_column(String(32))

    class PriceRequestModel(Base):
        __tablename__ = "price_requests"
        id: Mapped[int] = mapped_column(Integer, primary_key=True)
        conversation_message_id: Mapped[int] = mapped_column(ForeignKey("conversation_messages.id"))
        price_pair_id: Mapped[int | None] = mapped_column(ForeignKey("price_pairs.id"), nullable=True)
        raw_pair_text: Mapped[str | None] = mapped_column(String(128), nullable=True)
        status: Mapped[str] = mapped_column(String(32))

    class BotResponseModel(Base):
        __tablename__ = "bot_responses"
        id: Mapped[int] = mapped_column(Integer, primary_key=True)
        conversation_message_id: Mapped[int] = mapped_column(ForeignKey("conversation_messages.id"))
        response_type: Mapped[str] = mapped_column(String(64))
        text: Mapped[str] = mapped_column(Text)
        delivered: Mapped[bool] = mapped_column(Boolean, default=False)
