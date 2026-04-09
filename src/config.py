"""Configuration management for persistent settings."""
import json
import os

CONFIG_FILE = "config.json"

DEFAULT_CONFIG = {
    "model_id": "gpt-4o-mini",
    "model_base_url": None,
    "api_keys": {
        "openai": "",
        "google": "",
        "openrouter": "",
        "omnirouter": "",
        "huggingface": "",
        "together": "",
        "groq": ""
    }
}


def load_config():
    """Load configuration from file."""
    config_path = os.path.join(os.path.dirname(__file__), CONFIG_FILE)
    
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except:
            pass
    
    return DEFAULT_CONFIG.copy()


def save_config(config):
    """Save configuration to file."""
    config_path = os.path.join(os.path.dirname(__file__), CONFIG_FILE)
    
    try:
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        return True
    except:
        return False


def get_api_key_for_provider(config, provider):
    """Get API key for specific provider."""
    provider_map = {
        "OpenAI": "openai",
        "Google AI": "google",
        "OpenRouter (Free)": "openrouter",
        "Omni Router": "omnirouter",
        "Hugging Face (Free)": "huggingface",
        "Together AI (Free Tier)": "together",
        "Groq (Free)": "groq"
    }
    
    key_name = provider_map.get(provider, "openai")
    return config["api_keys"].get(key_name, "")
