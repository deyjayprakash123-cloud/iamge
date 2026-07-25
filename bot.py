import io
import logging
import asyncio
import sys
from telegram import Update
from telegram.constants import ChatAction, ParseMode
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

import config
from ai_assistant import process_multimodal_request, clear_user_history

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


def is_authorized(chat_id: int, user_id: int) -> bool:
    """Check if the user/chat is allowed to use the bot."""
    if not config.ALLOWED_CHAT_IDS:
        return True
    return chat_id in config.ALLOWED_CHAT_IDS or user_id in config.ALLOWED_CHAT_IDS


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler for /start command."""
    user_name = update.effective_user.first_name if update.effective_user else "there"
    welcome_text = (
        f"🔓 **Hello {user_name}!**\n\n"
        "Welcome to your **Uncensored AI Assistant for Everyone** 🌐✨\n\n"
        "Powered by model: `{model}`\n\n"
        "**What I can process:**\n"
        "💬 **Text Prompts**: Ask me anything candidly.\n"
        "🖼️ **Images**: Send photos for vision analysis & questions.\n"
        "🎙️ **Audio & Voice Notes**: Send voice messages or audio files.\n\n"
        "**Commands:**\n"
        "• `/clear` - Reset conversation memory\n"
        "• `/help` - View usage guide & features"
    ).format(model=config.OPENROUTER_MODEL)

    await update.message.reply_text(welcome_text, parse_mode=ParseMode.MARKDOWN)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler for /help command."""
    help_text = (
        "ℹ️ **Uncensored Multimodal AI Guide**\n\n"
        "1. **Text Messages**: Just type your question or prompt.\n"
        "2. **Images**: Attach an image with an optional caption.\n"
        "3. **Voice/Audio**: Record a voice note or send an audio file.\n"
        "4. **Memory**: Use `/clear` to start a fresh chat context.\n\n"
        "⚡ Model: `{model}`"
    ).format(model=config.OPENROUTER_MODEL)
    await update.message.reply_text(help_text, parse_mode=ParseMode.MARKDOWN)


async def clear_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler to clear user chat context."""
    user_id = update.effective_user.id
    clear_user_history(user_id)
    await update.message.reply_text("🧹 **Conversation history cleared!** Starting fresh.", parse_mode=ParseMode.MARKDOWN)


async def handle_multimodal_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Unified handler for text, photos, and audio/voice messages."""
    if not update.effective_chat or not update.effective_user:
        return

    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    if not is_authorized(chat_id, user_id):
        await update.message.reply_text("⛔ **Access Denied**: You are not authorized to use this bot.")
        return

    message = update.message
    text_prompt = message.caption or message.text or ""

    image_bytes = None
    image_mime = "image/jpeg"

    audio_bytes = None
    audio_mime = "audio/ogg"

    # Handle Photo Input
    if message.photo:
        await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.TYPING)
        # Select highest resolution photo
        photo = message.photo[-1]
        photo_file = await context.bot.get_file(photo.file_id)
        byte_array = await photo_file.download_as_bytearray()
        image_bytes = bytes(byte_array)

    # Handle Voice Note or Audio Input
    elif message.voice or message.audio:
        await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.TYPING)
        audio_obj = message.voice or message.audio
        audio_file = await context.bot.get_file(audio_obj.file_id)
        byte_array = await audio_file.download_as_bytearray()
        audio_bytes = bytes(byte_array)
        audio_mime = audio_obj.mime_type or "audio/ogg"

    # Show typing status
    await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.TYPING)

    # Send status message
    status_msg = await message.reply_text("🧠 *Thinking...*", parse_mode=ParseMode.MARKDOWN)

    try:
        response_text = await process_multimodal_request(
            user_id=user_id,
            text_prompt=text_prompt,
            image_bytes=image_bytes,
            image_mime=image_mime,
            audio_bytes=audio_bytes,
            audio_mime=audio_mime,
        )

        # Delete status message & reply with AI answer
        await status_msg.delete()

        # Send long responses in chunks if necessary (Telegram limit is 4096 chars)
        if len(response_text) <= 4000:
            await message.reply_text(response_text, parse_mode=ParseMode.MARKDOWN)
        else:
            for chunk in [response_text[i:i+4000] for i in range(0, len(response_text), 4000)]:
                await message.reply_text(chunk, parse_mode=ParseMode.MARKDOWN)

    except Exception as e:
        logger.error(f"Error processing multimodal request: {e}", exc_info=True)
        # Fallback without markdown if markdown parsing failed
        try:
            await status_msg.edit_text(f"❌ Error: {str(e)[:300]}")
        except Exception:
            await message.reply_text(f"❌ Error: {str(e)[:300]}")


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    """Global exception handler."""
    logger.error(f"Exception handling update {update}: {context.error}")


def main():
    """Start the bot using Long Polling."""
    token = config.TELEGRAM_BOT_TOKEN
    if not token:
        logger.critical("FATAL: TELEGRAM_BOT_TOKEN environment variable is missing!")
        sys.exit(1)

    logger.info(f"Starting Uncensored AI Assistant with model {config.OPENROUTER_MODEL}...")
    app = ApplicationBuilder().token(token).build()

    # Add Command Handlers
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("clear", clear_command))
    app.add_handler(CommandHandler("reset", clear_command))

    # Add Multimodal Message Handler (Text, Photo, Voice, Audio)
    app.add_handler(MessageHandler(
        filters.TEXT | filters.PHOTO | filters.VOICE | filters.AUDIO,
        handle_multimodal_message
    ))

    # Add global error handler
    app.add_error_handler(error_handler)

    logger.info("Bot started successfully! Polling for updates...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
