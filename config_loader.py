"""Read config.json and check that it has everything the dashboard needs. Check a file in the terminal: python config.py examples/config_missing_key.json"""

import json
import sys
from pathlib import Path

REQUIRED_KEYS = {
    "client_name": str,
    "variable_id": int,
    "periods": str,
    "tracked_items": list,
    "display": dict,
}

REQUIRED_DISPLAY_KEYS = {
    "unit": str,
    "refresh_minutes": int,
}


class ConfigError(Exception):
    """Raised when the config file is missing, broken, or incomplete."""


def _check_keys(data: dict, required: dict, where: str = "") -> None:
    """Check that all required keys are present in the data dictionary."""
    for key, expected_type in required.items():
        name = f"{where}.{key}"
        if key not in data:
            raise ConfigError(f"Missing required key: '{name}'")
        if not isinstance(data[key], expected_type):
            raise ConfigError(
                f"'{name}' must be {expected_type.__name__}, "
                f"but got {type(data[key]).__name__}"
            )


def load_config(path: str) -> dict:
    """Load the config file, check it, and return the data as a dictionary."""
    file = Path(path)
    if not file.exists():
        raise ConfigError(f"Config file not found: {path}")

    try:
        data = json.loads(file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as ext:
        raise ConfigError(
            f"{path} is not valid JSON (line {ext.lineno}): {ext.msg}"
        ) from None

    if not isinstance(data, dict):
        raise ConfigError(f"{path} must be a JSON object {{ ... }}")

    _check_keys(data, REQUIRED_KEYS)
    _check_keys(data["display"], REQUIRED_DISPLAY_KEYS, where="display")

    if data["display"]["refresh_minutes"] <= 1:
        raise ConfigError("'display.refresh_minutes' must be 1 or more")
    if not data["tracked_items"]:
        raise ConfigError("'tracked_items' is empty. Add at least one item to track.")

    for number, item in enumerate(data["tracked_items"]):
        if not isinstance(item, dict) or not item.get("name"):
            raise ConfigError(f"Missing required key: 'tracked_items[{number}].name'")

    return data


if __name__ == "__main__":
    config_path = sys.argv[1] if len(sys.argv) > 1 else "config.json"
    try:
        config = load_config(config_path)
    except ConfigError as ext:
        print(f"Config error: {ext}")
        sys.exit(1)
    print(f"OK: {config_path} tracks {len(config['tracked_items'])} items")
