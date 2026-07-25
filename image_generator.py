import io
import re
import base64
import random
import urllib.parse
import aiohttp
import logging
import config

logger = logging.getLogger(__name__)

# Try importing optional SDKs gracefully
try:
    from openai import AsyncOpenAI
    openai_available = True
except ImportError:
    openai_available = False

try:
    from google import genai
    from google.genai import types
    gemini_available = True
except ImportError:
    gemini_available = False


async def generate_image(prompt: str, provider: str = None) -> bytes:
    """
    Generates an image from a text prompt using the selected provider.
    Returns image bytes. Raises Exception if generation fails.
    """
    if not provider:
        provider = config.auto_detect_provider()

    logger.info(f"Generating image with provider: '{provider}' for prompt: '{prompt}'")

    if provider == "openrouter":
        return await _generate_openrouter(prompt)
    elif provider == "openai":
        return await _generate_openai(prompt)
    elif provider == "huggingface":
        return await _generate_huggingface(prompt)
    elif provider == "gemini":
        return await _generate_gemini(prompt)
    else:
        return await _generate_pollinations(prompt)


async def _generate_openrouter(prompt: str) -> bytes:
    """
    Generate image via OpenRouter using google/gemini-2.5-flash-image (or specified model).
    Handles both standard image generation endpoints and chat completion returns.
    """
    if not config.OPENROUTER_API_KEY:
        raise ValueError("OPENROUTER_API_KEY is not set in environment variables.")

    model_name = config.OPENROUTER_MODEL
    headers = {
        "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
        "HTTP-Referer": "https://github.com/telegram-image-bot",
        "X-Title": "Telegram Image Bot",
        "Content-Type": "application/json"
    }

    async with aiohttp.ClientSession() as session:
        # First Attempt: Try standard images/generations endpoint
        img_gen_url = "https://openrouter.ai/api/v1/images/generations"
        payload = {
            "model": model_name,
            "prompt": prompt,
            "n": 1,
            "size": "1024x1024"
        }

        try:
            async with session.post(img_gen_url, headers=headers, json=payload, timeout=aiohttp.ClientTimeout(total=90)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    if "data" in data and len(data["data"]) > 0:
                        first_item = data["data"][0]
                        if "url" in first_item and first_item["url"]:
                            async with session.get(first_item["url"]) as img_resp:
                                if img_resp.status == 200:
                                    return await img_resp.read()
                        elif "b64_json" in first_item and first_item["b64_json"]:
                            return base64.b64decode(first_item["b64_json"])
        except Exception as e:
            logger.warning(f"OpenRouter images/generations endpoint failed: {e}. Trying chat/completions fallback...")

        # Second Attempt: Chat Completions fallback for Gemini image generation models
        chat_url = "https://openrouter.ai/api/v1/chat/completions"
        chat_payload = {
            "model": model_name,
            "messages": [
                {
                    "role": "user",
                    "content": f"Generate a detailed image based on this prompt: {prompt}"
                }
            ]
        }

        async with session.post(chat_url, headers=headers, json=chat_payload, timeout=aiohttp.ClientTimeout(total=90)) as resp:
            if resp.status == 200:
                data = await resp.json()
                choices = data.get("choices", [])
                if choices:
                    message = choices[0].get("message", {})
                    content = message.get("content", "")

                    # Check for base64 data URI in content (data:image/png;base64,...)
                    b64_match = re.search(r"data:image/(?:png|jpeg|jpg|webp);base64,([A-Za-z0-9+/=]+)", content)
                    if b64_match:
                        return base64.b64decode(b64_match.group(1))

                    # Check for Markdown URL ![text](http...)
                    url_match = re.search(r"https?://[^\s\)]+\.(?:png|jpg|jpeg|webp)(?:\?[^\s\)]*)?", content, re.IGNORECASE)
                    if not url_match:
                        url_match = re.search(r"https?://[^\s\)]+", content)

                    if url_match:
                        image_url = url_match.group(0)
                        async with session.get(image_url) as img_resp:
                            if img_resp.status == 200:
                                return await img_resp.read()

                    raise RuntimeError(f"OpenRouter response did not contain a valid image URL or base64 data: '{content[:200]}'")
            else:
                err_text = await resp.text()
                raise RuntimeError(f"OpenRouter API error (HTTP {resp.status}): {err_text[:300]}")


async def _generate_pollinations(prompt: str) -> bytes:
    """Free image generation via Pollinations.ai"""
    seed = random.randint(1, 999999)
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1024&nologo=true&seed={seed}"

    async with aiohttp.ClientSession() as session:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=60)) as resp:
            if resp.status == 200:
                return await resp.read()
            else:
                text = await resp.text()
                raise RuntimeError(f"Pollinations AI returned HTTP status {resp.status}: {text[:200]}")


async def _generate_openai(prompt: str) -> bytes:
    """Generate image via OpenAI DALL-E 3 / DALL-E 2"""
    if not openai_available:
        raise ImportError("OpenAI SDK is not installed.")
    if not config.OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY is not set in environment variables.")

    client = AsyncOpenAI(api_key=config.OPENAI_API_KEY)
    response = await client.images.generate(
        model=config.OPENAI_MODEL,
        prompt=prompt,
        n=1,
        size="1024x1024",
        quality=config.OPENAI_QUALITY if config.OPENAI_MODEL == "dall-e-3" else "standard",
        response_format="url",
    )

    image_url = response.data[0].url
    async with aiohttp.ClientSession() as session:
        async with session.get(image_url) as resp:
            if resp.status == 200:
                return await resp.read()
            else:
                raise RuntimeError(f"Failed to download image from OpenAI URL: HTTP {resp.status}")


async def _generate_huggingface(prompt: str) -> bytes:
    """Generate image via Hugging Face Inference API"""
    if not config.HF_TOKEN:
        raise ValueError("HF_TOKEN (Hugging Face API Token) is not set in environment variables.")

    model_name = config.HF_MODEL
    url = f"https://api-inference.huggingface.co/models/{model_name}"
    headers = {
        "Authorization": f"Bearer {config.HF_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {"inputs": prompt}

    async with aiohttp.ClientSession() as session:
        async with session.post(url, headers=headers, json=payload, timeout=aiohttp.ClientTimeout(total=90)) as resp:
            if resp.status == 200:
                return await resp.read()
            elif resp.status == 503:
                raise RuntimeError("Hugging Face model is currently loading. Please try again in 30 seconds.")
            else:
                err_text = await resp.text()
                raise RuntimeError(f"Hugging Face API Error ({resp.status}): {err_text[:300]}")


async def _generate_gemini(prompt: str) -> bytes:
    """Generate image via Google Gemini / Imagen 3"""
    if not gemini_available:
        raise ImportError("google-genai SDK is not installed.")
    if not config.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is not set in environment variables.")

    client = genai.Client(api_key=config.GEMINI_API_KEY)
    result = client.models.generate_images(
        model="imagen-3.0-generate-002",
        prompt=prompt,
        config=types.GenerateImagesConfig(
            number_of_images=1,
            aspect_ratio="1:1",
            output_mime_type="image/jpeg",
        )
    )

    if result.generated_images:
        return result.generated_images[0].image.image_bytes
    else:
        raise RuntimeError("No image was returned by Gemini Imagen.")
