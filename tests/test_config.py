"""Unit tests for llm_search_lite.config."""

import os
from pathlib import Path

import pytest
import yaml

from llm_search_lite.config import load_config, _resolve_env_vars, _find_default_config
from llm_search_lite.errors import ConfigError


class TestLoadConfig:
    def test_load_config_from_dict(self):
        """Test loading config from dict."""
        config = {
            "llm_providers": {
                "openai": {
                    "api_key": "sk-test",
                    "base_url": "https://api.openai.com/v1",
                }
            }
        }
        result = load_config(config)
        assert result["llm_providers"]["openai"]["api_key"] == "sk-test"

    def test_load_config_from_file(self, tmp_path):
        """Test loading config from YAML file."""
        config_file = tmp_path / "providers.yaml"
        config_data = {
            "llm_providers": {
                "openai": {
                    "api_key": "sk-test",
                    "base_url": "https://api.openai.com/v1",
                }
            }
        }
        with open(config_file, "w") as f:
            yaml.dump(config_data, f)

        result = load_config(config_file)
        assert result["llm_providers"]["openai"]["api_key"] == "sk-test"

    def test_load_config_file_not_found(self):
        """Test error when config file doesn't exist."""
        with pytest.raises(ConfigError, match="Configuration file not found"):
            load_config("nonexistent.yaml")

    def test_load_config_invalid_yaml(self, tmp_path):
        """Test error when YAML is invalid."""
        config_file = tmp_path / "invalid.yaml"
        with open(config_file, "w") as f:
            f.write("invalid: yaml: content: [")

        with pytest.raises(ConfigError, match="Invalid YAML"):
            load_config(config_file)

    def test_load_config_empty_file(self, tmp_path):
        """Test loading empty YAML file returns empty dict."""
        config_file = tmp_path / "empty.yaml"
        with open(config_file, "w") as f:
            f.write("")

        result = load_config(config_file)
        assert result == {}

    def test_load_config_none_returns_empty_or_default(self, tmp_path, monkeypatch):
        """Test load_config(None) returns empty dict or finds default."""
        # Ensure no default config exists in test environment
        fake_home = tmp_path / "home"
        fake_home.mkdir()
        monkeypatch.setenv("HOME", str(fake_home))
        monkeypatch.chdir(tmp_path)

        result = load_config(None)
        assert result == {}


class TestEnvVarResolution:
    def test_resolve_env_vars_simple(self, monkeypatch):
        """Test simple environment variable resolution."""
        monkeypatch.setenv("TEST_KEY", "sk-12345")
        config = {"api_key": "${TEST_KEY}"}
        result = _resolve_env_vars(config)
        assert result["api_key"] == "sk-12345"

    def test_resolve_env_vars_nested(self, monkeypatch):
        """Test nested environment variable resolution."""
        monkeypatch.setenv("API_KEY", "sk-123")
        monkeypatch.setenv("BASE_URL", "https://api.example.com")
        config = {
            "provider": {
                "api_key": "${API_KEY}",
                "base_url": "${BASE_URL}",
            }
        }
        result = _resolve_env_vars(config)
        assert result["provider"]["api_key"] == "sk-123"
        assert result["provider"]["base_url"] == "https://api.example.com"

    def test_resolve_env_vars_in_list(self, monkeypatch):
        """Test environment variable resolution in lists."""
        monkeypatch.setenv("KEY1", "value1")
        monkeypatch.setenv("KEY2", "value2")
        config = {"keys": ["${KEY1}", "${KEY2}", "static"]}
        result = _resolve_env_vars(config)
        assert result["keys"] == ["value1", "value2", "static"]

    def test_resolve_env_vars_missing_raises_error(self):
        """Test error when environment variable is not set."""
        config = {"api_key": "${NONEXISTENT_VAR}"}
        with pytest.raises(ConfigError, match="Environment variable 'NONEXISTENT_VAR' not set"):
            _resolve_env_vars(config)

    def test_resolve_env_vars_no_vars(self):
        """Test config without env vars passes through unchanged."""
        config = {
            "api_key": "sk-static",
            "base_url": "https://api.example.com",
            "nested": {"value": 123},
        }
        result = _resolve_env_vars(config)
        assert result == config

    def test_resolve_env_vars_partial_match(self, monkeypatch):
        """Test string with both env var and static text."""
        monkeypatch.setenv("HOST", "api.example.com")
        config = {"url": "https://${HOST}/v1"}
        result = _resolve_env_vars(config)
        assert result["url"] == "https://api.example.com/v1"


class TestFindDefaultConfig:
    def test_find_default_config_current_dir(self, tmp_path, monkeypatch):
        """Test finding providers.yaml in current directory."""
        monkeypatch.chdir(tmp_path)
        config_file = tmp_path / "providers.yaml"
        config_file.touch()

        result = _find_default_config()
        assert result == Path("providers.yaml")

    def test_find_default_config_home_config(self, tmp_path, monkeypatch):
        """Test finding config in ~/.config/llm-search-lite/."""
        # Create fake home directory
        fake_home = tmp_path / "home"
        config_dir = fake_home / ".config" / "llm-search-lite"
        config_dir.mkdir(parents=True)
        config_file = config_dir / "providers.yaml"
        config_file.touch()

        monkeypatch.setenv("HOME", str(fake_home))
        monkeypatch.chdir(tmp_path)  # No providers.yaml in current dir

        result = _find_default_config()
        assert result == config_file

    def test_find_default_config_not_found(self, tmp_path, monkeypatch):
        """Test returns None when no config found."""
        fake_home = tmp_path / "home"
        fake_home.mkdir()

        monkeypatch.setenv("HOME", str(fake_home))
        monkeypatch.chdir(tmp_path)

        result = _find_default_config()
        assert result is None
