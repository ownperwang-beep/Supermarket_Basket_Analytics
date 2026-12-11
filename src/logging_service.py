
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


LOGGER_NAME = "supermarket_analytics"


def setup_logging(config_manager):
    """
    Initialise application logging.

    Uses a rotating file to prevent unlimited
    log growth.
    """

    logger = logging.getLogger(LOGGER_NAME)

    level_name = config_manager.get(
        "logging", "level", "INFO"
    )

    logger.setLevel(
        getattr(logging, level_name)
    )

    logger.propagate = False

    # Avoid creating duplicate handlers on reruns
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()

    enabled = config_manager.get(
        "logging", "enabled", True
    )

    if not enabled:
        logger.addHandler(logging.NullHandler())
        return logger

    log_path = config_manager.get_path(
        "logging", "file"
    )

    log_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    file_handler = RotatingFileHandler(
        filename=log_path,
        maxBytes=1_000_000,
        backupCount=3,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | "
        "%(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    file_handler.setFormatter(formatter)

    logger.addHandler(file_handler)

    return logger


def get_logger():
    """Retrieve the application's shared logger."""

    return logging.getLogger(LOGGER_NAME)
