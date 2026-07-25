import os
from dotenv import load_dotenv

# Load variables from .env file if running locally
load_dotenv()

# Telegram Bot Token
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()

# Image Provider: "openrouter", "pollinations", "openai", "huggingface", "gemini"
IMAGE_PROVIDER = os.getenv("IMAGE_PROVIDER", "openrouter").strip().lower()

# API Keys
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "google/gemini-2.5-flash-image").strip()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "dall-e-3").strip()
OPENAI_QUALITY = os.getenv("OPENAI_QUALITY", "standard").strip()

HF_TOKEN = os.getenv("HF_TOKEN", "").strip() or os.getenv("HUGGINGFACE_API_KEY", "").strip()
HF_MODEL = os.getenv("HF_MODEL", "black-forest-labs/FLUX.1-schnell").strip()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

# Allowed Chat IDs for restricted access (Optional)
# Accepts comma-separated list of integer Chat IDs or User IDs
raw_chat_ids = os.getenv("ALLOWED_CHAT_IDS", "").strip()
if raw_chat_ids:
    ALLOWED_CHAT_IDS = set()
    for item in raw_chat_ids.split(","):
        item = item.strip()
        if item:
            try:
                ALLOWED_CHAT_IDS.add(int(item))
            except ValueError:
                pass
else:
    ALLOWED_CHAT_IDS = set()


def auto_detect_provider() -> str:
    """Auto-detect image provider based on configured API keys if not explicitly forced."""
    if IMAGE_PROVIDER in ["openrouter", "openai", "huggingface", "gemini", "pollinations"]:
        # Check if requested provider has key, else auto-fallback
        if IMAGE_PROVIDER == "openrouter" and not OPENROUTER_API_KEY:
            pass # fallthrough
        elif IMAGE_PROVIDER == "openai" and not OPENAI_API_KEY:
            pass # fallthrough
        elif IMAGE_PROVIDER == "huggingface" and not HF_TOKEN:
            pass # fallthrough
        elif IMAGE_PROVIDER == "gemini" and not GEMINI_API_KEY:
            pass # fallthrough
        else:
            return IMAGE_PROVIDER

    if OPENROUTER_API_KEY:
        return "openrouter"
    elif OPENAI_API_KEY:
        return "openai"
    elif HF_TOKEN:
        return "huggingface"
    elif GEMINI_API_KEY:
        return "gemini"
    else:
        return "pollinations"

