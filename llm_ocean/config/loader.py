import os
import yaml
from typing import Union, Dict, Any
from pathlib import Path
from .models import RootConfig


def load_config(config_path: Union[str, Path]) -> RootConfig:
    """
    Load configuration from YAML file, validate with Pydantic.
    """
    config_path = Path(config_path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    
    with open(config_path, 'r', encoding='utf-8') as f:
        raw = yaml.safe_load(f)
    
    # Substitute environment variables in raw dict
    raw = _substitute_env_vars(raw)
    
    config = RootConfig(**raw)
    return config


def _substitute_env_vars(data: Any) -> Any:
    """
    Recursively substitute environment variables in strings.
    Supports ${VAR_NAME} syntax.
    """
    if isinstance(data, str):
        if data.startswith('${') and data.endswith('}'):
            var_name = data[2:-1]
            value = os.environ.get(var_name)
            if value is None:
                raise ValueError(f"Environment variable {var_name} not set")
            return value
        return data
    elif isinstance(data, dict):
        return {k: _substitute_env_vars(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [_substitute_env_vars(item) for item in data]
    else:
        return data


def create_default_config() -> Dict[str, Any]:
    """
    Generate a default configuration with 5 popular OpenRouter models.
    Updated with working model IDs based on OpenRouter availability.
    """
    return {
        "llms": [
            {
                "name": "GPT-4o-mini",
                "model_id": "openai/gpt-4o-mini",
                "api_key_env": "OPENROUTER_API_KEY",
                "personality": "Corporate helpful assistant - heavy safety alignment, neutral-conciliatory tone",
                "icon": "🏢",
                "temperature": 0.0,
                "max_tokens": 4000
            },
            {
                "name": "Claude 3.5 Haiku",
                "model_id": "anthropic/claude-3-5-haiku",
                "api_key_env": "OPENROUTER_API_KEY",
                "personality": "Constitutional AI cautious - distinct refusal patterns, verbose uncertainty explanations",
                "icon": "⚖️",
                "temperature": 0.0,
                "max_tokens": 4000
            },
            {
                "name": "Gemini 2.0 Flash",
                "model_id": "google/gemini-2.0-flash-001",
                "api_key_env": "OPENROUTER_API_KEY",
                "personality": "Google efficiency-optimized - concise, factual, slightly robotic detachment",
                "icon": "⚡",
                "temperature": 0.0,
                "max_tokens": 4000
            },
            {
                "name": "Grok 3 Mini",
                "model_id": "x-ai/grok-3-mini",
                "api_key_env": "OPENROUTER_API_KEY",
                "personality": "Anti-woke witty/rebellious - less refusal on edgy topics, Musk Twitter-native personality",
                "icon": "🦊",
                "temperature": 0.0,
                "max_tokens": 4000
            },
            {
                "name": "Mistral Small 24B",
                "model_id": "mistralai/mistral-small-24b-instruct-2501",
                "api_key_env": "OPENROUTER_API_KEY",
                "personality": "European direct/blunt - less American corporate safety, multilingual bias",
                "icon": "🥖",
                "temperature": 0.0,
                "max_tokens": 4000
            }
        ],
        "test_config": {
            "question_count": 60,
            "runs_per_model": 3,
            "temperature": 0.0,
            "max_tokens": 4000,
            "timeout_seconds": 60,
            "max_retries": 3,
            "backoff_factor": 2.0
        },
        "scoring_config": {
            "use_five_factor_e_norms": False,
            "calculate_percentiles": True,
            "confidence_interval": 0.95
        }
    }