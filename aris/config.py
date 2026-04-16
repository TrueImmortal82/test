"""Configuration management for Aris."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml


class Config:
    """Aris configuration manager."""

    DEFAULT_CONFIG = {
        "model": "gpt-4",
        "max_iterations": 12,
        "workspace_path": "~/.aris/workspace",
        "session_dir": "~/.aris/sessions",
    }

    def __init__(self, config_path: Path | None = None):
        """Initialize config manager.
        
        Args:
            config_path: Path to config file. Defaults to ~/.aris/config.yaml
        """
        self._config_path = config_path or self._default_config_path()
        self._config: dict[str, Any] = {}
        self._load()

    def _default_config_path(self) -> Path:
        """Get default config path."""
        return Path.home() / ".aris" / "config.yaml"

    def _load(self) -> None:
        """Load configuration from file."""
        self._config = self.DEFAULT_CONFIG.copy()
        
        if self._config_path.exists():
            with open(self._config_path) as f:
                user_config = yaml.safe_load(f) or {}
                self._config.update(user_config)
        
        self._ensure_directories()

    def _ensure_directories(self) -> None:
        """Ensure required directories exist."""
        workspace = self.workspace_path
        session_dir = self.session_dir
        
        workspace.mkdir(parents=True, exist_ok=True)
        session_dir.mkdir(parents=True, exist_ok=True)

    def get(self, key: str, default: Any = None) -> Any:
        """Get config value."""
        return self._config.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Set config value and save."""
        self._config[key] = value
        self.save()

    def save(self) -> None:
        """Save configuration to file."""
        self._config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._config_path, "w") as f:
            yaml.safe_dump(self._config, f, default_flow_style=False)

    @property
    def model(self) -> str:
        """Get default model."""
        return self._config["model"]

    @property
    def max_iterations(self) -> int:
        """Get max iterations."""
        return self._config["max_iterations"]

    @property
    def workspace_path(self) -> Path:
        """Get workspace path."""
        return Path(os.path.expanduser(self._config["workspace_path"]))

    @property
    def session_dir(self) -> Path:
        """Get session directory path."""
        return Path(os.path.expanduser(self._config["session_dir"]))


def get_config() -> Config:
    """Get global config instance."""
    return Config()