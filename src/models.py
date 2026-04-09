"""Model configuration for different AI providers."""

MODELS = {
    "OpenAI": {
        "gpt-4o": {"name": "GPT-4o", "base_url": None},
        "gpt-4o-mini": {"name": "GPT-4o Mini", "base_url": None},
        "gpt-4-turbo": {"name": "GPT-4 Turbo", "base_url": None},
    },
    "Google AI": {
        "gemini-2.5-flash": {"name": "Gemini 2.5 Flash", "base_url": "https://generativelanguage.googleapis.com/v1beta"},
        "gemini-3-pro": {"name": "Gemini 3 Pro", "base_url": "https://generativelanguage.googleapis.com/v1beta"},
        "gemini-3-flash": {"name": "Gemini 3 Flash", "base_url": "https://generativelanguage.googleapis.com/v1beta"},
        "gemini-3.1-flash-lite": {"name": "Gemini 3.1 Flash Lite", "base_url": "https://generativelanguage.googleapis.com/v1beta"},
        "gemma-4-31b": {"name": "Gemma 4 31B", "base_url": "https://generativelanguage.googleapis.com/v1beta"},
    },
    "OpenRouter (Free)": {
        "qwen/qwen3.6-plus:free": {"name": "Qwen 3.6 Plus (Free)", "base_url": "https://openrouter.ai/api/v1"},
        "nvidia/nemotron-3-super-120b-a12b:free": {"name": "NVIDIA Nemotron 3 Super (Free)", "base_url": "https://openrouter.ai/api/v1"},
    },
    "Omni Router": {
        "gpt-4o": {"name": "GPT-4o (Omni)", "base_url": "https://api.omnirouter.ai/v1"},
        "claude-3-5-sonnet": {"name": "Claude 3.5 Sonnet (Omni)", "base_url": "https://api.omnirouter.ai/v1"},
        "gemini-pro": {"name": "Gemini Pro (Omni)", "base_url": "https://api.omnirouter.ai/v1"},
    },
    "Hugging Face (Free)": {
        "Qwen/Qwen2.5-72B-Instruct": {"name": "Qwen 2.5 72B", "base_url": "https://router.huggingface.co/v1"},
        "mistralai/Mistral-7B-Instruct-v0.3": {"name": "Mistral 7B", "base_url": "https://router.huggingface.co/v1"},
        "meta-llama/Llama-3.2-3B-Instruct": {"name": "Llama 3.2 3B", "base_url": "https://router.huggingface.co/v1"},
    },
    "Together AI (Free Tier)": {
        "Qwen/Qwen2.5-72B-Instruct-Turbo": {"name": "Qwen 2.5 72B Turbo", "base_url": "https://api.together.xyz/v1"},
        "mistralai/Mistral-7B-Instruct-v0.3": {"name": "Mistral 7B", "base_url": "https://api.together.xyz/v1"},
        "meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo": {"name": "Llama 3.1 8B", "base_url": "https://api.together.xyz/v1"},
    },
    "Groq (Free)": {
        "llama-3.1-70b-versatile": {"name": "Llama 3.1 70B", "base_url": "https://api.groq.com/openai/v1"},
        "llama-3.1-8b-instant": {"name": "Llama 3.1 8B", "base_url": "https://api.groq.com/openai/v1"},
        "mixtral-8x7b-32768": {"name": "Mixtral 8x7B", "base_url": "https://api.groq.com/openai/v1"},
        "gemma2-9b-it": {"name": "Gemma 2 9B", "base_url": "https://api.groq.com/openai/v1"},
    }
}

def get_all_models():
    """Get flat list of all models with provider info."""
    models_list = []
    for provider, models in MODELS.items():
        for model_id, model_info in models.items():
            models_list.append({
                "provider": provider,
                "model_id": model_id,
                "name": model_info["name"],
                "base_url": model_info["base_url"]
            })
    return models_list
