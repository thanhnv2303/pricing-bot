# Smoke Test Results: Price Chat Bot

**Date**: 2026-04-20

## Local Development Harness

Command:

```bash
PYTHONPATH=src python3 -m pricing_bot.main --message 'eth usdt'
PYTHONPATH=src python3 -m pricing_bot.main --message 'uro/vnd'
```

Result:

```text
ETH/USDT is 3250.10 USDT. Source: demo demo quote.
EUR/VND is 27300 VND. Source: demo demo quote.
```

Status: PASS

## Automated Checks

- `python3 -m py_compile $(find src tests -name '*.py' | sort)`: PASS
- `ruff check . --fix`: PASS
- `pytest -q`: PASS, 24 tests
- `mypy src`: PASS

## Live Platform Smoke

Telegram and Discord live smoke tests were not run because real bot tokens are
not available in the workspace. The platform adapter behavior is covered by unit
tests and cross-platform contract tests.
