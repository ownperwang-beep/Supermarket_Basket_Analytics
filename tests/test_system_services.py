
import json
import logging

import pytest

from src.config_manager import ConfigManager
from src.logging_service import setup_logging


@pytest.fixture
def config_file(tmp_path):
    """Create a temporary configuration file."""

    config = {
        "application": {
            "name": "Test Application",
            "version": "1.0",
            "debug": False
        },
        "database": {
            "path": "database/test.db",
            "schema_path": "database/schema.sql",
            "demo_path": "outputs/demo.db"
        },
        "analytics": {
            "top_items_limit": 10,
            "top_members_limit": 10,
            "graph_top_k": 5,
            "graph_max_top_k": 15
        },
        "interface": {
            "max_display_records": 200,
            "page_title": "Test Dashboard"
        },
        "logging": {
            "enabled": True,
            "level": "INFO",
            "file": str(
                tmp_path / "logs" / "application.log"
            )
        }
    }

    path = tmp_path / "config.json"

    path.write_text(
        json.dumps(config),
        encoding="utf-8"
    )

    return path


def test_configuration_loading(config_file):
    """Test whether configuration is loaded."""

    manager = ConfigManager(config_file)

    assert manager.get(
        "application", "name"
    ) == "Test Application"

    assert manager.get(
        "analytics", "graph_top_k"
    ) == 5

    assert manager.get(
        "interface", "max_display_records"
    ) == 200


def test_invalid_configuration(tmp_path):
    """Test missing configuration sections."""

    path = tmp_path / "invalid.json"

    path.write_text(
        json.dumps({"application": {}}),
        encoding="utf-8"
    )

    with pytest.raises(ValueError):
        ConfigManager(path)


def test_logging_output(config_file):
    """Test logging file creation and output."""

    manager = ConfigManager(config_file)

    logger = setup_logging(manager)

    log_path = manager.get_path(
        "logging", "file"
    )

    try:
        logger.info("Logging test completed")

        for handler in logger.handlers:
            handler.flush()

        assert log_path.exists()

        content = log_path.read_text(
            encoding="utf-8"
        )

        assert "Logging test completed" in content
        assert "INFO" in content

    finally:
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
            handler.close()

        logger.addHandler(logging.NullHandler())
