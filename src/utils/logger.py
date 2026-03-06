"""Centralized logging configuration using loguru.

This module provides a single ``get_logger`` factory that every other
module in the project should use instead of the stdlib ``logging``
module.  An ``InterceptHandler`` bridges stdlib loggers so that
third-party libraries (FastAPI, uvicorn, SQLAlchemy …) automatically
route their output through loguru as well.

Usage::

    from src.utils.logger import get_logger

    logger = get_logger(__name__)
    logger.info("Hello from {module}", module=__name__)
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from typing import Any

from loguru import logger

# ---------------------------------------------------------------------------
# Default configuration — overridden at runtime by ``setup_logging``
# ---------------------------------------------------------------------------
_DEFAULT_FORMAT = (
    "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
    "<level>{level: <8}</level> | "
    "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> — "
    "<level>{message}</level>"
)

_DEFAULT_LEVEL = "INFO"
_LOG_DIR = Path(__file__).resolve().parent.parent.parent / "logs"


# ---------------------------------------------------------------------------
# InterceptHandler — bridges stdlib ``logging`` → loguru
# ---------------------------------------------------------------------------
class InterceptHandler(logging.Handler):
    """A stdlib logging handler that forwards records to *loguru*.

    Attach this handler to the root logger so that libraries which use
    ``logging.getLogger()`` (e.g. ``uvicorn``, ``sqlalchemy``) also get
    their messages formatted and routed by loguru.
    """

    def emit(self, record: logging.LogRecord) -> None:
        """Forward a stdlib ``LogRecord`` to the loguru sink.

        Args:
            record: The stdlib log record to forward.
        """
        # Map stdlib level → loguru level
        try:
            level: str | int = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        # Find the caller frame outside the ``logging`` module.
        frame = logging.currentframe()
        depth = 2
        while frame and frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back  # type: ignore[assignment]
            depth += 1

        logger.opt(depth=depth, exception=record.exc_info).log(
            level, record.getMessage()
        )


# ---------------------------------------------------------------------------
# Public helpers
# ---------------------------------------------------------------------------

def setup_logging(
    level: str = _DEFAULT_LEVEL,
    log_format: str = _DEFAULT_FORMAT,
    log_file: str | None = None,
    rotation: str = "10 MB",
    retention: str = "7 days",
) -> None:
    """Configure loguru sinks and install the stdlib intercept handler.

    Call this once during application startup (e.g. in the FastAPI
    lifespan handler).

    Args:
        level: Minimum log level (``DEBUG``, ``INFO``, ``WARNING`` …).
        log_format: Loguru format string for console output.
        log_file: Optional path to a rotating log file.  When *None* a
            default ``logs/app.log`` file is used.
        rotation: Loguru rotation policy for the file sink.
        retention: Loguru retention policy for the file sink.
    """
    # Remove the default loguru sink so we can set our own.
    logger.remove()

    # Console sink
    logger.add(sys.stderr, format=log_format, level=level, colorize=True)

    # File sink
    if log_file is None:
        _LOG_DIR.mkdir(parents=True, exist_ok=True)
        log_file = str(_LOG_DIR / "app.log")

    logger.add(
        log_file,
        format=log_format,
        level=level,
        rotation=rotation,
        retention=retention,
        compression="zip",
    )

    # Bridge stdlib logging → loguru
    logging.basicConfig(handlers=[InterceptHandler()], level=0, force=True)
    for name in logging.root.manager.loggerDict:
        _logger = logging.getLogger(name)
        _logger.handlers = [InterceptHandler()]
        _logger.propagate = False


def get_logger(name: str) -> Any:
    """Return a contextualized loguru logger bound to *name*.

    Args:
        name: Typically ``__name__`` of the calling module.

    Returns:
        A loguru logger instance with *name* bound as context.
    """
    return logger.bind(name=name)
