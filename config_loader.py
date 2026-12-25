"""Read config.json and check that it has everything the dashboard needs.

Check a file in the terminal: python config_loader.py examples/config_missing_key.json
"""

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

# Plain words for each type, used in the messages.
TYPE_WORDS = {
    str: 'text in quotes, like "people"',
    int: "a whole number without quotes",
    list: "a list in square brackets [ ]",
    dict: "a group in curly brackets { }",
}
GOT_WORDS = {
    str: "text",
    int: "a number",
    float: "a decimal number",
    bool: "true/false",
    list: "a list",
    dict: "a group",
}


class ConfigError(Exception):
    """Raised when the config file is missing, broken, or incomplete."""


def _check_keys(data: dict, required: dict, where: str = "") -> None:
    """Check that all required keys are present and have the right type."""
    for key, expected_type in required.items():
        name = f"{where}.{key}" if where else key
        if key not in data:
            raise ConfigError(
                f"'{name}' is missing. Add it to the settings (see the README for an example)."
            )
        if not isinstance(data[key], expected_type):
            got = GOT_WORDS.get(type(data[key]), type(data[key]).__name__)
            raise ConfigError(
                f"'{name}' should be {TYPE_WORDS[expected_type]}, but it is {got}."
            )


def load_config(path: str) -> dict:
    """Load the config file, check it, and return the data as a dictionary."""
    file = Path(path)
    if not file.exists():
        raise ConfigError(
            f"Can't find the settings file '{path}'. Check the file name and the folder."
        )

    try:
        data = json.loads(file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as ext:
        raise ConfigError(
            f"'{path}' has a typing mistake on line {ext.lineno} ({ext.msg}). "
            "Look for a missing or extra comma, quote or bracket."
        ) from None

    if not isinstance(data, dict):
        raise ConfigError(f"'{path}' must start with {{ and end with }}.")

    _check_keys(data, REQUIRED_KEYS)
    _check_keys(data["display"], REQUIRED_DISPLAY_KEYS, where="display")

    if data["display"]["refresh_minutes"] < 1:
        raise ConfigError("'display.refresh_minutes' must be 1 or more.")
    if not data["tracked_items"]:
        raise ConfigError(
            '\'tracked_items\' is empty. Add at least one field, like { "name": "Education" }.'
        )

    for number, item in enumerate(data["tracked_items"], start=1):
        if not isinstance(item, dict) or not item.get("name"):
            raise ConfigError(
                f"Field number {number} in 'tracked_items' has no \"name\"."
            )

    return data


if __name__ == "__main__":
    config_path = sys.argv[1] if len(sys.argv) > 1 else "config.json"
    try:
        config = load_config(config_path)
    except ConfigError as ext:
        print(f"Problem in the settings: {ext}")
        sys.exit(1)
    print(
        f"OK: {config_path} is fine and tracks {len(config['tracked_items'])} fields."
    )
