import base64
import logging
import aiohttp
import config

logger = logging.getLogger(__name__)

# In-memory storage for user conversation context (max 10 turns per user)
user_conversations = {}
MAX_CONVERSATION_TURNS = 10


def clear_user_history(user_id: int):
    """Clear conversation context for a user."""
    if user_id in user_conversations:
        del user_conversations[user_id]


async def process_multimodal_request(
    user_id: int,
    text_prompt: str = None,
    image_bytes: bytes = None,
    image_mime: str = "image/jpeg",
    audio_bytes: bytes = None,
    audio_mime: str = "audio/ogg",
) -> str:
    """
    Processes text, image, or audio input using OpenRouter AI model (default: google/gemma-4-26b-a4b-it:free).
    Returns text response from the AI assistant.
    """
    if not config.OPENROUTER_API_KEY:
        raise ValueError("API limit reached or API key missing. Please contact the developer: @aerox_eco")

    model_name = config.OPENROUTER_MODEL

    # Initialize user history if not present
    if user_id not in user_conversations:
        user_conversations[user_id] = []

    history = user_conversations[user_id]

    # Construct system instruction
    system_message = {
        "role": "system",
        "content": (
            "You are a helpful, highly intelligent, creative, and engaging AI assistant for everyone. "
            "Powered and developed by Jayaprakash. "
            "You provide direct, accurate, and detailed answers to any question, prompt, image, or audio. "
            "Be polite, smart, and helpful."
        )
    }

    # Build multimodal content for the current user turn
    user_content = []

    # Text input
    if text_prompt:
        user_content.append({"type": "text", "text": text_prompt})

    # Image input
    if image_bytes:
        b64_img = base64.b64encode(image_bytes).decode("utf-8")
        data_uri = f"data:{image_mime};base64,{b64_img}"
        user_content.append({
            "type": "image_url",
            "image_url": {"url": data_uri}
        })
        if not text_prompt:
            user_content.append({"type": "text", "text": "Analyze and describe this image in detail."})

    # Audio input
    if audio_bytes:
        b64_audio = base64.b64encode(audio_bytes).decode("utf-8")
        audio_format = "ogg" if "ogg" in audio_mime else "mp3"
        user_content.append({
            "type": "input_audio",
            "input_audio": {
                "data": b64_audio,
                "format": audio_format
            }
        })
        if not text_prompt:
            user_content.append({"type": "text", "text": "Listen to this audio and respond to it."})

    # Fallback prompt if user sent empty content
    if not user_content:
        user_content.append({"type": "text", "text": "Hello!"})

    current_user_message = {"role": "user", "content": user_content if len(user_content) > 1 else user_content[0]["text"] if (len(user_content) == 1 and user_content[0]["type"] == "text") else user_content}

    # Keep conversation window within bounds
    messages = [system_message] + history[-MAX_CONVERSATION_TURNS:] + [current_user_message]

    headers = {
        "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
        "HTTP-Referer": "https://github.com/deyjayprakash123-cloud/iamge",
        "X-Title": "Jayaprakash AI Assistant",
        "Content-Type": "application/json"
    }

    payload = {
        "model": model_name,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 2048,
    }

    logger.info(f"Sending multimodal request to OpenRouter model: {model_name} for user {user_id}")

    async with aiohttp.ClientSession() as session:
        chat_url = "https://openrouter.ai/api/v1/chat/completions"
        async with session.post(chat_url, headers=headers, json=payload, timeout=aiohttp.ClientTimeout(total=120)) as resp:
            if resp.status == 200:
                data = await resp.json()
                choices = data.get("choices", [])
                if choices:
                    ai_reply = choices[0].get("message", {}).get("content", "").strip()

                    if not ai_reply:
                        ai_reply = "I received your message, but the response was empty. Please try again."

                    # Update user history
                    history.append({"role": "user", "content": text_prompt or "[Multimodal Input]"})
                    history.append({"role": "assistant", "content": ai_reply})

                    return ai_reply

                raise RuntimeError("OpenRouter returned an empty response.")
            elif resp.status == 429:
                raise RuntimeError("API limit reached. Please contact the developer: @aerox_eco")
            else:
                err_text = await resp.text()
                if "rate limit" in err_text.lower() or "quota" in err_text.lower() or "credits" in err_text.lower():
                    raise RuntimeError("API limit reached. Please contact the developer: @aerox_eco")
                raise RuntimeError(f"Service Error (HTTP {resp.status}): Please contact the developer: @aerox_eco")
