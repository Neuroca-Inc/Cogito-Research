"""Configuration loader for critique modules backed by ``config.json``."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, Optional


class ConfigLoader:
    """Load and expose project configuration from ``config.json``."""

    def __init__(self, config_path: str | None = None, *, eager_load: bool = False):
        root_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        self.config_path = config_path or os.path.join(root_dir, "config.json")
        self._config: Optional[Dict[str, Any]] = None
        if eager_load:
            self._config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        if not os.path.exists(self.config_path):
            return {}
        with open(self.config_path, "r", encoding="utf-8") as handle:
            parsed = json.load(handle)
        return parsed if isinstance(parsed, dict) else {}

    def _ensure_loaded(self) -> None:
        if self._config is None:
            self._config = self._load_config()

    @property
    def config(self) -> Dict[str, Any]:
        self._ensure_loaded()
        return self._config or {}

    @config.setter
    def config(self, value: Optional[Dict[str, Any]]) -> None:
        self._config = value

    def get_section(self, section: str) -> Dict[str, Any]:
        value = self.config.get(section, {})
        return value if isinstance(value, dict) else {}

    def get(self, section: str, key: str, default: Any = None) -> Any:
        return self.get_section(section).get(key, default)

    def get_latex_config(self) -> Dict[str, Any]:
        return self.get_section("latex")

    def get_api_config(self) -> Dict[str, Any]:
        return self.get_section("api")

    def get_reasoning_tree_config(self) -> Dict[str, Any]:
        return self.get_section("reasoning_tree")

    def get_council_orchestrator_config(self) -> Dict[str, Any]:
        return self.get_section("council_orchestrator")


config_loader = ConfigLoader()
