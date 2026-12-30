"""Configuration loading and environment variable interpolation."""

import os
import re
from pathlib import Path
from typing import Any

import yaml

from .errors import ConfigError


def load_config(config_path: str | Path) -> dict[str, Any]:
    """Load configuration from YAML file with environment variable interpolation.

    Args:
        config_path: Path to YAML configuration file.

    Returns:
        Configuration dictionary with environment variables resolved.

    Raises:
        ConfigError: If file doesn't exist or is invalid YAML.
    """
    config_path = Path(config_path)

    if not config_path.exists():
        raise ConfigError(f"Configuration file not found: {config_path}")

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise ConfigError(f"Invalid YAML in {config_path}: {e}")

    if config is None:
        config = {}

    # Resolve environment variables in the entire config
    return _resolve_env_vars(config)


def _resolve_env_vars(obj: Any) -> Any:
    """Recursively resolve environment variables in config values.

    Supports ${VAR_NAME} syntax for environment variable interpolation.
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
