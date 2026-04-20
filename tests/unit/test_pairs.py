from __future__ import annotations

from pricing_bot.domain.pairs import parse_pair


def test_default_pair_normalization() -> None:
    examples = {
        "EUR/VND": "EUR/VND",
        "usd/vnd": "USD/VND",
        "euro/usdt": "EUR/USDT",
        "bnb/usdt": "BNB/USDT",
        "eth usdt": "ETH/USDT",
        "ethusdt": "ETH/USDT",
        "xaut/usdt": "XAUT/USDT",
        "uro/vnd": "EUR/VND",
    }
    for raw, expected in examples.items():
        pair = parse_pair(raw)
        assert pair is not None
        assert pair.normalized_symbol == expected


def test_non_pair_returns_none() -> None:
    assert parse_pair("hello bot") is None
