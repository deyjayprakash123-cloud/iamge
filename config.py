import os
from dotenv import load_dotenv

# Load variables from .env file if running locally
load_dotenv()

# Telegram Bot Token
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()

# OpenRouter Configuration
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "google/gemma-4-26b-a4b-it:free").strip()

# Allowed Chat IDs for restricted access (Optional)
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
