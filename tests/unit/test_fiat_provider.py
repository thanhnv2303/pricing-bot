from __future__ import annotations

from pricing_bot.providers.exchangerate_fiat import ExchangeRateFiatProvider, extract_rate


def test_frankfurter_rate_response_parsing() -> None:
    data = [{"date": "2026-04-20", "base": "USD", "quote": "VND", "rate": 25000.0}]
    assert extract_rate(data, "VND") == 25000.0


def test_legacy_exchange_rate_response_parsing() -> None:
    data = {"conversion_rates": {"VND": 25000.0}}
    assert extract_rate(data, "VND") == 25000.0


def test_default_fiat_provider_uses_frankfurter_v2() -> None:
    provider = ExchangeRateFiatProvider()
    assert provider.base_url == "https://api.frankfurter.dev/v2/rates"
    assert provider._uses_frankfurter_v2() is True
