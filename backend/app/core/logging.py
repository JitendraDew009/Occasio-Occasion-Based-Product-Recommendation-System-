"""Centralized logging configuration for Occasio."""

import logging
import logging.config

from app.core.config import get_settings


def configure_logging() -> None:
    """Configure consistent application-wide logging."""

    settings = get_settings()

    log_level = (
        "DEBUG"
        if settings.app_env.lower() == "development"
        else "INFO"
    )

    logging_config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "standard": {
                "format": (
                    "%(asctime)s | "
                    "%(levelname)-8s | "
                    "%(name)s | "
                    "%(message)s"
                ),
                "datefmt": "%Y-%m-%d %H:%M:%S",
            }
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "level": log_level,
                "formatter": "standard",
                "stream": "ext://sys.stdout",
            }
        },
        "root": {
            "level": log_level,
            "handlers": ["console"],
        },
    }

    logging.config.dictConfig(logging_config)


def get_logger(name: str) -> logging.Logger:
    """Return a named logger for an application module."""

    return logging.getLogger(name)
