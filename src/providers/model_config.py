"""Central model/provider configuration accessors sourced from ``config.json``."""

from __future__ import annotations

import logging
import os
from typing import Any, Dict

from src.critique_module.config_loader import config_loader
from .decorators import cache_result

logger = logging.getLogger(__name__)


@cache_result(ttl=60)
def get_primary_provider() -> str:
    """Return the configured primary provider key."""

    return str(config_loader.get("api", "primary_provider", "openai")).lower()


@cache_result(ttl=60)
def get_api_config() -> Dict[str, Any]:
    """Return full API configuration mapping."""

    return dict(config_loader.get_api_config())


@cache_result(ttl=60)
def get_anthropic_config() -> Dict[str, Any]:
    """Return Anthropic provider configuration from ``config.json``."""

    api_config = get_api_config()
    entry = api_config.get("anthropic", {})
    return dict(entry) if isinstance(entry, dict) else {}


@cache_result(ttl=60)
def get_deepseek_config() -> Dict[str, Any]:
    """Return DeepSeek provider configuration from ``config.json``."""

    api_config = get_api_config()
    entry = api_config.get("deepseek", {})
    return dict(entry) if isinstance(entry, dict) else {}


@cache_result(ttl=60)
def get_openai_config() -> Dict[str, Any]:
    """Return OpenAI provider configuration with optional environment model override."""

    api_config = get_api_config()
    entry = api_config.get("openai", {})
    openai_config = dict(entry) if isinstance(entry, dict) else {}
    env_model = os.getenv("OPENAI_MODEL") or os.getenv("OPENAI_DEFAULT_MODEL")
    if env_model:
        openai_config["model"] = env_model
    return openai_config


@cache_result(ttl=60)
def get_gemini_config() -> Dict[str, Any]:
    """Return Gemini provider configuration from ``config.json``."""

    api_config = get_api_config()
    entry = api_config.get("gemini", {})
    return dict(entry) if isinstance(entry, dict) else {}
