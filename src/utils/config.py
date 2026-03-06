"""Centralized configuration management.

Loads YAML config files from ``configs/`` and environment variables
from ``.env`` using ``python-dotenv``, then exposes typed Pydantic
settings objects for every part of the application.

Usage::

    from src.utils.config import get_settings

    settings = get_settings()
    print(settings.ollama.model)       # "llama3.2"
    print(settings.vapi.api_url)       # "https://api.vapi.ai"
"""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings

from src.utils.logger import get_logger

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Locate project root (two levels up from src/utils/)
# ---------------------------------------------------------------------------
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
_CONFIGS_DIR = _PROJECT_ROOT / "configs"

# Load .env before Pydantic reads environment variables
load_dotenv(_PROJECT_ROOT / ".env")


# ---------------------------------------------------------------------------
# YAML loader
# ---------------------------------------------------------------------------

def _load_yaml(filename: str) -> Dict[str, Any]:
    """Load a YAML file from the ``configs/`` directory.

    Args:
        filename: Name of the YAML file (e.g. ``model_config.yaml``).

    Returns:
        Parsed YAML as a dictionary, or empty dict if file not found.
    """
    path = _CONFIGS_DIR / filename
    if not path.exists():
        logger.warning("Config file not found: {path}", path=path)
        return {}
    with open(path, "r") as fh:
        data = yaml.safe_load(fh) or {}
    logger.info("Loaded config from {path}", path=path)
    return data


# ---------------------------------------------------------------------------
# Pydantic settings models
# ---------------------------------------------------------------------------

class OllamaSettings(BaseSettings):
    """Settings for the local Ollama LLM server.

    Attributes:
        base_url: HTTP base URL for the Ollama API.
        model: Model identifier to use for chat inference.
        max_tokens: Maximum tokens for model responses.
        temperature: Sampling temperature for generation.
    """

    base_url: str = Field("http://localhost:11434", alias="ollama_base_url")
    model: str = Field("llama3.2", alias="ollama_model")
    max_tokens: int = Field(2048)
    temperature: float = Field(0.7)

    class Config:
        env_file = ".env"
        extra = "ignore"
        populate_by_name = True


class VapiSettings(BaseSettings):
    """Settings for the Vapi voice-agent platform.

    Attributes:
        api_key: Private API key for server-side Vapi calls.
        public_key: Public key used in the browser widget.
        api_url: Base URL for the Vapi REST API.
    """

    api_key: Optional[str] = Field(None, alias="vapi_api_key")
    public_key: Optional[str] = Field(None, alias="vapi_public_key")
    api_url: str = Field("https://api.vapi.ai", alias="vapi_api_url")

    class Config:
        env_file = ".env"
        extra = "ignore"
        populate_by_name = True


class DatabaseSettings(BaseModel):
    """Settings for the SQLite database.

    Attributes:
        url: SQLAlchemy connection string.
    """

    url: str = Field(
        default_factory=lambda: f"sqlite:///{_PROJECT_ROOT / 'database.db'}"
    )


class LoggingSettings(BaseModel):
    """Settings for the application logger.

    Attributes:
        level: Minimum log level.
        format: Loguru format string.
        output_path: Path to the rotating log file.
    """

    level: str = "INFO"
    format: str = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> — "
        "<level>{message}</level>"
    )
    output_path: str = str(_PROJECT_ROOT / "logs" / "app.log")


class AppSettings(BaseModel):
    """Root settings object aggregating all sub-configurations.

    Attributes:
        ollama: Ollama LLM server settings.
        vapi: Vapi voice platform settings.
        database: SQLite database settings.
        logging: Logging settings.
    """

    ollama: OllamaSettings = Field(default_factory=OllamaSettings)
    vapi: VapiSettings = Field(default_factory=VapiSettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)


# ---------------------------------------------------------------------------
# Public accessor
# ---------------------------------------------------------------------------

@lru_cache(maxsize=1)
def get_settings() -> AppSettings:
    """Return the global application settings (cached).

    YAML values from ``configs/`` are merged first, then environment
    variables can override them via the Pydantic ``env_file`` mechanism.

    Returns:
        A fully-resolved ``AppSettings`` instance.
    """
    model_cfg = _load_yaml("model_config.yaml")
    logging_cfg = _load_yaml("logging_config.yaml")

    ollama_overrides = model_cfg.get("ollama", {})
    logging_overrides = logging_cfg.get("logging", {})

    return AppSettings(
        ollama=OllamaSettings(**{
            **ollama_overrides,
            **{k: v for k, v in os.environ.items()
               if k.lower().startswith("ollama_")},
        }),
        vapi=VapiSettings(),
        database=DatabaseSettings(),
        logging=LoggingSettings(**logging_overrides),
    )
