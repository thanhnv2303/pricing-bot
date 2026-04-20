from __future__ import annotations

from pricing_bot.application.response_service import ResponseService
from pricing_bot.domain.messages import InboundMessage


def test_clarification_response_contract() -> None:
    response = ResponseService().clarification(InboundMessage.dev("bad/pair"), "bad/pair")
    assert response.response_type == "clarification"
    assert "clearer pair symbol" in response.text


def test_unknown_pair_does_not_expose_internal_errors() -> None:
    response = ResponseService().safe_error(InboundMessage.dev("bad/pair"))
    assert response.response_type == "error"
    assert "Traceback" not in response.text
