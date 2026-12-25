import json

import pytest

from config_loader import ConfigError, load_config

GOOD_CONFIG = {
    "client_name": "Test Client",
    "variable_id": 2479,
    "periods": "124;125",
    "tracked_items": [
        {"name": "Agriculture"},
        {"name": "Manufacturing"},
    ],
    "display": {"unit": "people", "refresh_minutes": 60},
}


def write_config(tmp_path, data) -> str:
    """Save data as a JSON file in a temporary folder and return the path."""
    file = tmp_path / "config.json"
    file.write_text(json.dumps(data), encoding="utf-8")
    return str(file)


def test_good_config(tmp_path):
    config = load_config(write_config(tmp_path, GOOD_CONFIG))
    assert config["client_name"] == "Test Client"
    assert len(config["tracked_items"]) == 2


def test_missing_key_is_named(tmp_path):
    data = GOOD_CONFIG.copy()
    del data["variable_id"]
    with pytest.raises(ConfigError, match="'variable_id' is missing"):
        load_config(write_config(tmp_path, data))


def test_missing_display_key_is_named(tmp_path):
    data = {**GOOD_CONFIG, "display": {"unit": "people"}}
    with pytest.raises(ConfigError, match="'display.refresh_minutes'"):
        load_config(write_config(tmp_path, data))


def test_item_without_name(tmp_path):
    data = {**GOOD_CONFIG, "tracked_items": [{"name": "Agriculture"}, {}]}
    with pytest.raises(
        ConfigError, match=r"Field number 2 in 'tracked_items' has no \"name\""
    ):
        load_config(write_config(tmp_path, data))


def test_wrong_type(tmp_path):
    data = {**GOOD_CONFIG, "variable_id": "2479"}
    with pytest.raises(ConfigError, match="'variable_id' should be a whole number"):
        load_config(write_config(tmp_path, data))


def test_broken_json(tmp_path):
    file = tmp_path / "config.json"
    file.write_text('{"client_name": "Test",}', encoding="utf-8")
    with pytest.raises(ConfigError, match="has a typing mistake on line 1"):
        load_config(str(file))


def test_file_not_found(tmp_path):
    with pytest.raises(ConfigError, match="Can't find the settings file"):
        load_config(str(tmp_path / "nothing.json"))


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
