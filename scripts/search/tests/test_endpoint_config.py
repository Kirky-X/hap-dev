"""Malformed shapes must not break importing the online search command."""
from scripts.search._http import _load_endpoints


def test_non_object_config_falls_back(tmp_path):
    config = tmp_path / "config.json"
    config.write_text("[]", encoding="utf-8")
    assert _load_endpoints(config) == {}


def test_explicit_endpoint_settings_are_preserved(tmp_path):
    config = tmp_path / "config.json"
    config.write_text('{"endpoints":{"developer":{"host":"example.test"}}}', encoding="utf-8")
    assert _load_endpoints(config) == {"developer": {"host": "example.test"}}
