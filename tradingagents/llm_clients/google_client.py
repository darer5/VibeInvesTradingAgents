from __future__ import annotations

import time
import logging
import re
import asyncio
from typing import Any, Optional

from langchain_google_genai import ChatGoogleGenerativeAI

from .base_client import BaseLLMClient, normalize_content
from .validators import validate_model

logger = logging.getLogger(__name__)


def _get_retry_delay(error_msg: str, attempt: int, base_delay: int = 5) -> float:
    """Extract wait time from Google error message or use exponential backoff."""
    # e.g., "Please retry in 47.127427706s."
    match = re.search(r"retry in (\d+(?:\.\d+)?)s", error_msg)
    if match:
        return float(match.group(1)) + 1.0  # Add 1s buffer
    return base_delay * (2**attempt)


class NormalizedChatGoogleGenerativeAI(ChatGoogleGenerativeAI):
    """ChatGoogleGenerativeAI with normalized content output and rate limit retries.

    Gemini 3 models return content as list of typed blocks.
    This normalizes to string and adds robust retries for 429 errors.
    """

    def invoke(self, input, config=None, **kwargs):
        max_retries = kwargs.pop("max_retries", 5)

        for attempt in range(max_retries):
            try:
                return normalize_content(super().invoke(input, config, **kwargs))
            except Exception as e:
                error_msg = str(e)
                if ("429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg) and attempt < max_retries - 1:
                    delay = _get_retry_delay(error_msg, attempt)
                    logger.warning(
                        f"Google API rate limit hit (429). Retrying in {delay:.2f}s... "
                        f"(Attempt {attempt + 1}/{max_retries})"
                    )
                    time.sleep(delay)
                else:
                    raise

    async def ainvoke(self, input, config=None, **kwargs):
        max_retries = kwargs.pop("max_retries", 5)

        for attempt in range(max_retries):
            try:
                return normalize_content(await super().ainvoke(input, config, **kwargs))
            except Exception as e:
                error_msg = str(e)
                if ("429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg) and attempt < max_retries - 1:
                    delay = _get_retry_delay(error_msg, attempt)
                    logger.warning(
                        f"Google API async rate limit hit (429). Retrying in {delay:.2f}s... "
                        f"(Attempt {attempt + 1}/{max_retries})"
                    )
                    await asyncio.sleep(delay)
                else:
                    raise

    def stream(self, input, config=None, **kwargs):
        max_retries = kwargs.pop("max_retries", 5)

        for attempt in range(max_retries):
            try:
                for chunk in super().stream(input, config, **kwargs):
                    # Normalize content if it's a list (Gemini 3 block format)
                    if hasattr(chunk, "content") and isinstance(chunk.content, list):
                        chunk.content = normalize_content(chunk.content)
                    yield chunk
                return
            except Exception as e:
                error_msg = str(e)
                if ("429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg) and attempt < max_retries - 1:
                    delay = _get_retry_delay(error_msg, attempt)
                    logger.warning(
                        f"Google API stream rate limit hit (429). Retrying in {delay:.2f}s... "
                        f"(Attempt {attempt + 1}/{max_retries})"
                    )
                    time.sleep(delay)
                else:
                    raise

    async def astream(self, input, config=None, **kwargs):
        max_retries = kwargs.pop("max_retries", 5)

        for attempt in range(max_retries):
            try:
                async for chunk in super().astream(input, config, **kwargs):
                    # Normalize content if it's a list
                    if hasattr(chunk, "content") and isinstance(chunk.content, list):
                        chunk.content = normalize_content(chunk.content)
                    yield chunk
                return
            except Exception as e:
                error_msg = str(e)
                if ("429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg) and attempt < max_retries - 1:
                    delay = _get_retry_delay(error_msg, attempt)
                    logger.warning(
                        f"Google API astream rate limit hit (429). Retrying in {delay:.2f}s... "
                        f"(Attempt {attempt + 1}/{max_retries})"
                    )
                    await asyncio.sleep(delay)
                else:
                    raise


class GoogleClient(BaseLLMClient):
    """Client for Google Gemini models."""

    def __init__(self, model: str, base_url: Optional[str] = None, **kwargs):
        super().__init__(model, base_url, **kwargs)

    def get_llm(self) -> Any:
        """Return configured ChatGoogleGenerativeAI instance."""
        self.warn_if_unknown_model()
        llm_kwargs = {"model": self.model}

        if self.base_url:
            llm_kwargs["base_url"] = self.base_url

        for key in ("timeout", "max_retries", "callbacks", "http_client", "http_async_client"):
            if key in self.kwargs:
                llm_kwargs[key] = self.kwargs[key]

        # Unified api_key maps to provider-specific google_api_key
        google_api_key = self.kwargs.get("api_key") or self.kwargs.get("google_api_key")
        if google_api_key:
            llm_kwargs["google_api_key"] = google_api_key

        # Map thinking_level to appropriate API param based on model
        # Gemini 3 Pro: low, high
        # Gemini 3 Flash: minimal, low, medium, high
        # Gemini 2.5: thinking_budget (0=disable, -1=dynamic)
        thinking_level = self.kwargs.get("thinking_level")
        if thinking_level:
            model_lower = self.model.lower()
            if "gemini-3" in model_lower:
                # Gemini 3 Pro doesn't support "minimal", use "low" instead
                if "pro" in model_lower and thinking_level == "minimal":
                    thinking_level = "low"
                llm_kwargs["thinking_level"] = thinking_level
            else:
                # Gemini 2.5: map to thinking_budget
                llm_kwargs["thinking_budget"] = -1 if thinking_level == "high" else 0

        return NormalizedChatGoogleGenerativeAI(**llm_kwargs)

    def validate_model(self) -> bool:
        """Validate model for Google."""
        return validate_model("google", self.model)
