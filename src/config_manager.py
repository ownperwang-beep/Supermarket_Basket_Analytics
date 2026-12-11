
import json
from copy import deepcopy
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]


class ConfigManager:
    """
    Load and validate application configuration.
    """

    REQUIRED_SECTIONS = (
        "application",
        "database",
        "analytics",
        "interface",
        "logging"
    )

    def __init__(self, config_path=None):
        self.config_path = Path(
            config_path
            if config_path is not None
            else BASE_DIR / "config.json"
        )

        self.base_dir = BASE_DIR

        self.config = self.load_config()

    def load_config(self):
        """Read and validate a JSON configuration file."""

        if not self.config_path.is_file():
            raise FileNotFoundError(
                f"Configuration not found: "
                f"{self.config_path}"
            )

        with self.config_path.open(
            "r", encoding="utf-8"
        ) as file:
            config = json.load(file)

        if not isinstance(config, dict):
            raise ValueError(
                "Configuration must be a JSON object."
            )

        missing = [
            section
            for section in self.REQUIRED_SECTIONS
            if section not in config
        ]

        if missing:
            raise ValueError(
                f"Missing configuration sections: {missing}"
            )

        for section in self.REQUIRED_SECTIONS:
            if not isinstance(config[section], dict):
                raise ValueError(
                    f"Section must be an object: {section}"
                )

        required_keys = {
            "database": (
                "path", "schema_path", "demo_path"
            ),
            "analytics": (
                "top_items_limit",
                "top_members_limit",
                "graph_top_k",
                "graph_max_top_k"
            ),
            "interface": (
                "max_display_records", "page_title"
            ),
            "logging": (
                "enabled", "level", "file"
            )
        }

        for section, keys in required_keys.items():
            for key in keys:
                if key not in config[section]:
                    raise ValueError(
                        f"Missing setting: {section}.{key}"
                    )

        for section, key in (
            ("analytics", "top_items_limit"),
            ("analytics", "top_members_limit"),
            ("analytics", "graph_top_k"),
            ("analytics", "graph_max_top_k"),
            ("interface", "max_display_records")
        ):
            value = config[section][key]

            if (
                type(value) is not int
                or value <= 0
            ):
                raise ValueError(
                    f"{section}.{key} must be "
                    f"a positive integer."
                )

        if (
            config["analytics"]["graph_top_k"]
            > config["analytics"]["graph_max_top_k"]
        ):
            raise ValueError(
                "graph_top_k exceeds graph_max_top_k."
            )

        if type(config["logging"]["enabled"]) is not bool:
            raise ValueError(
                "logging.enabled must be a boolean."
            )

        allowed_levels = {
            "DEBUG", "INFO", "WARNING",
            "ERROR", "CRITICAL"
        }

        if config["logging"]["level"] not in allowed_levels:
            raise ValueError("Invalid logging level.")

        for section, key in (
            ("database", "path"),
            ("database", "schema_path"),
            ("database", "demo_path"),
            ("logging", "file")
        ):
            value = config[section][key]

            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"{section}.{key} must be a path."
                )

        return config

    def get(self, section, key, default=None):
        """Retrieve a configuration setting."""

        return self.config.get(
            section, {}
        ).get(key, default)

    def get_path(self, section, key):
        """Resolve a configured path against project root."""

        value = self.get(section, key)

        if value is None:
            raise KeyError(
                f"Missing path: {section}.{key}"
            )

        path = Path(value)

        if not path.is_absolute():
            path = self.base_dir / path

        return path.resolve()

    def get_all(self):
        """Return a defensive copy of configuration."""

        return deepcopy(self.config)
