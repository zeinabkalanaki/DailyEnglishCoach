from __future__ import annotations

import logging

from pathlib import Path
from logging.handlers import RotatingFileHandler
from typing import Final


PROJECT_ROOT: Final[Path] = (
    Path(__file__).resolve().parents[2]
)

LOG_DIRECTORY: Final[Path] = (
    PROJECT_ROOT / "logs"
)

LOG_FILE: Final[Path] = (
    LOG_DIRECTORY / "daily_english_coach.log"
)

LOGGER_NAME: Final[str] = (
    "DailyEnglishCoach"
)

LOG_FORMAT: Final[str] = (
    "%(asctime)s | "
    "%(levelname)-8s | "
    "%(name)s | "
    "%(message)s"
)

MAX_LOG_SIZE: Final[int] = (
    5 * 1024 * 1024
)

BACKUP_COUNT: Final[int] = 3


def configure_logging(
    level: int = logging.INFO,
) -> logging.Logger:

    logger = logging.getLogger(
        LOGGER_NAME
    )

    logger.setLevel(level)

    logger.propagate = False

    # Prevent duplicate handlers.
    if logger.handlers:
        return logger

    LOG_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    formatter = logging.Formatter(
        LOG_FORMAT
    )

    # Console handler
    console_handler = logging.StreamHandler()

    console_handler.setLevel(
        logging.INFO
    )

    console_handler.setFormatter(
        formatter
    )

    # Rotating file handler
    file_handler = RotatingFileHandler(
        filename=LOG_FILE,
        maxBytes=MAX_LOG_SIZE,
        backupCount=BACKUP_COUNT,
        encoding="utf-8",
    )

    file_handler.setLevel(level)

    file_handler.setFormatter(
        formatter
    )

    logger.addHandler(
        console_handler
    )

    logger.addHandler(
        file_handler
    )

    return logger


def get_logger(
    name: str,
) -> logging.Logger:

    return logging.getLogger(
        f"{LOGGER_NAME}.{name}"
    )