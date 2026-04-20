from __future__ import annotations

from pricing_bot.application.response_service import ResponseService
from pricing_bot.domain.messages import InboundMessage


def test_safe_error_does_not_expose_secret_words() -> None:
    response = ResponseService().safe_error(InboundMessage.dev("token=secret traceback"))
    lowered = response.text.lower()
    assert "secret" not in lowered
    assert "traceback" not in lowered
    assert response.response_type == "error"
