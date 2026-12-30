"""Configuration loading and environment variable interpolation."""

import os
import re
from pathlib import Path
from typing import Any

import yaml

from .errors import ConfigError


def load_config(config: str | Path | dict) -> dict[str, Any]:
    """Load configuration from dict, YAML file, or default search paths.

    Args:
        config: Can be:
            - dict: Configuration dictionary directly
            - str/Path: Path to YAML configuration file
            - None: Search default paths (~/.config/llm-search-lite/providers.yaml,
                    ./providers.yaml)

    Returns:
        Configuration dictionary with environment variables resolved.

    Raises:
        ConfigError: If config is invalid or file doesn't exist.
    """
    if config is None:
        config_path = _find_default_config()
        if config_path is None:
            return {}
        config = config_path

    if isinstance(config, dict):
        # Direct dict configuration
        return _resolve_env_vars(config)

    # File path configuration
    config_path = Path(config)

    if not config_path.exists():
        raise ConfigError(f"Configuration file not found: {config_path}")

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config_dict = yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise ConfigError(f"Invalid YAML in {config_path}: {e}")

    if config_dict is None:
        config_dict = {}

    # Resolve environment variables in the entire config
    return _resolve_env_vars(config_dict)


def _find_default_config() -> Path | None:
    """Search for default configuration file.

    Search order:
        1. ./providers.yaml (current directory)
        2. ~/.config/llm-search-lite/providers.yaml
        3. ~/.llm-search-lite/providers.yaml

    Returns:
        Path to config file if found, None otherwise.
    """
    candidates = [
        Path("providers.yaml"),
        Path.home() / ".config" / "llm-search-lite" / "providers.yaml",
        Path.home() / ".llm-search-lite" / "providers.yaml",
    ]

    for path in candidates:
        if path.exists():
            return path

    return None


def _resolve_env_vars(obj: Any) -> Any:
    """Recursively resolve environment variables in config values.

    Supports ${VAR_NAME} syntax for environment variable interpolation.
    Works on any string value in the config, including api_key fields.
    """
    if isinstance(obj, dict):
        return {k: _resolve_env_vars(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_resolve_env_vars(item) for item in obj]
    elif isinstance(obj, str):
        # Replace ${VAR_NAME} with environment variable value
        pattern = r"\$\{([^}]+)\}"

        def replace_env_var(match):
            var_name = match.group(1)
            env_value = os.getenv(var_name)
            if env_value is None:
                raise ConfigError(
                    f"Environment variable '{var_name}' not set. "
                    f"Please set it or remove '${{{var_name}}}' from config."
                )
            return env_value

        return re.sub(pattern, replace_env_var, obj)
    else:
        return obj
