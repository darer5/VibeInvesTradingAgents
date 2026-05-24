# Repository Guidelines

## Project Structure & Module Organization

This is a Python 3.10+ A-share and mutual-fund multi-agent research framework. Core code lives in `tradingagents/`: agent roles are under `tradingagents/agents/`, orchestration graphs under `tradingagents/graph/`, data adapters under `tradingagents/dataflows/`, and model/provider logic under `tradingagents/llm_clients/`. The Typer CLI is in `cli/`, the core web API services are in `web/`, utility checks are in `scripts/`, examples are in `examples/`, visual assets are in `assets/`, generated reports are in `reports/`, and tests are in `tests/`.

## Build, Test, and Development Commands

- `pip install -e .`: install the project in editable mode with runtime dependencies from `pyproject.toml`.
- `tradingagents`: launch the interactive CLI after installation.
- `tradingagents --help`: inspect CLI options.
- `tradingagents-api`: launch the web backend API gateway.
- `pytest`: run the full test suite configured by `pyproject.toml`.
- `pytest tests/test_signal_processing.py -q`: run one focused test module during iteration.
- `python scripts/verify_new_config.py`: validate configuration-related changes when touching LLM or runtime settings.

## Coding Style & Naming Conventions

Follow existing Python style: 4-space indentation, explicit imports, type hints where they clarify interfaces, and descriptive snake_case names for modules, functions, variables, and test files. Keep public classes in PascalCase. Prefer small, testable functions in dataflows and validators; keep prompt and agent behavior changes close to the relevant agent module. Preserve Chinese-facing prompts and A-share terminology where already used.

## Testing Guidelines

Tests use `pytest` with markers defined in `pyproject.toml`: `unit`, `integration`, and `smoke`. Place new tests in `tests/` using the `test_*.py` pattern. Add focused coverage for ticker normalization, structured output, data quality gates, checkpoint resume behavior, and LLM provider validation when those areas change. Mark tests that require external APIs as `integration`.

## Commit & Pull Request Guidelines

Recent history uses Conventional Commit style, for example `feat: ...`, `fix: ...`, and scoped forms such as `fix(analysts): ...`. Keep commits focused and explain user-visible behavior changes. Pull requests should include a concise summary, test results, linked issues when relevant, screenshots for `web/` UI changes, and notes about any new environment variables, API keys, cache files, or report-generation side effects.

## Security & Configuration Tips

Do not commit API keys, `.env` files, local caches, generated logs, or personal reports. Treat outputs under `reports/` and `~/.tradingagents/logs/` as generated artifacts unless a fixture is intentionally added. Document new provider settings in `README.md` and validate them with targeted tests or `scripts/verify_new_config.py`.
