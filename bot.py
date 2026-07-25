import io
import logging
import asyncio
import sys
from telegram import Update, InputFile
from telegram.constants import ChatAction, ParseMode
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

import config
from image_generator import generate_image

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
        f"👋 **Hello {user_name}!**\n\n"
        "I am an **AI Image Generator Bot** 🎨✨\n\n"
        "Just send me any prompt describing the image you want to create!\n\n"
        "**Example prompts:**\n"
        "• `A futuristic cybernetic cat in Tokyo neon lights, 8k render`\n"
        "• `Oil painting of a serene mountain lake at sunrise`\n"
        "• `Minimalist logo of a glowing phoenix`\n\n"
        "Active AI Provider: `{provider}`\n"
        "Type /help for more information."
    ).format(provider=config.auto_detect_provider().upper())

    await update.message.reply_text(
        welcome_text,
        parse_mode=ParseMode.MARKDOWN
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler for /help command."""
    help_text = (
        "ℹ️ **How to use this Bot:**\n\n"
        "1. Simply type your prompt directly into this chat.\n"
        "2. Wait a few seconds while your image is created.\n"
        "3. You can also use the `/generate <prompt>` command.\n\n"
        "⚙️ **Commands:**\n"
        "• `/start` - Welcome message & quick guide\n"
        "• `/help` - Usage instructions\n"
        "• `/generate <prompt>` - Generate image from text\n"
        "• `/info` - Check bot status & current provider\n"
    )
    await update.message.reply_text(help_text, parse_mode=ParseMode.MARKDOWN)


async def info_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler for /info command."""
    provider = config.auto_detect_provider()
    info_text = (
        "🤖 **Bot Information:**\n\n"
        f"• **AI Provider:** `{provider.upper()}`\n"
        f"• **Access Control:** `{'Restricted' if config.ALLOWED_CHAT_IDS else 'Public'}`\n"
        "• **Status:** Operational 🟢"
    )
    await update.message.reply_text(info_text, parse_mode=ParseMode.MARKDOWN)


async def generate_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler for text messages and /generate command."""
    if not update.effective_chat or not update.effective_user:
        return

    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    # Check authorization if restriction enabled
    if not is_authorized(chat_id, user_id):
        await update.message.reply_text(
            "⛔ **Access Denied**: You are not authorized to use this bot.",
            parse_mode=ParseMode.MARKDOWN
        )
        return

    # Extract prompt
    if context.args:
        prompt = " ".join(context.args).strip()
    elif update.message and update.message.text:
        prompt = update.message.text.strip()
    else:
        prompt = ""

    if not prompt:
        await update.message.reply_text("Please provide a prompt! Example: `A magical forest with glowing mushrooms`", parse_mode=ParseMode.MARKDOWN)
        return

    # Send status message
    status_msg = await update.message.reply_text(
        "⏳ **Creating your image... Please wait a moment.** 🎨",
        parse_mode=ParseMode.MARKDOWN
    )

    try:
        # Show typing status on Telegram
        await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.UPLOAD_PHOTO)

        # Generate image asynchronously
        image_bytes = await generate_image(prompt)

        # Send image to chat
        photo_file = InputFile(io.BytesIO(image_bytes), filename="generated_image.png")
        caption_text = f"✨ **Prompt:** `{prompt[:900]}`\n🤖 **Provider:** {config.auto_detect_provider().upper()}"

        await update.message.reply_photo(
            photo=photo_file,
            caption=caption_text,
            parse_mode=ParseMode.MARKDOWN
        )

        # Delete status message
        await status_msg.delete()

    except Exception as e:
        logger.error(f"Error generating image: {e}", exc_info=True)
        error_message = (
            f"❌ **Failed to generate image.**\n\n"
            f"**Error:** `{str(e)[:300]}`\n\n"
            "Please try a different prompt or try again later."
        )
        await status_msg.edit_text(error_message, parse_mode=ParseMode.MARKDOWN)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    """Global exception handler."""
    logger.error(f"Exception handling update {update}: {context.error}")


def main():
    """Start the bot using Long Polling."""
    token = config.TELEGRAM_BOT_TOKEN
    if not token:
        logger.critical("FATAL: TELEGRAM_BOT_TOKEN environment variable is missing!")
        sys.exit(1)

    logger.info("Initializing Telegram Bot...")
    app = ApplicationBuilder().token(token).build()

    # Add Command Handlers
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("info", info_command))
    app.add_handler(CommandHandler("generate", generate_handler))

    # Add Text Message Handler (captures direct text messages as prompts)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, generate_handler))

    # Add global error handler
    app.add_error_handler(error_handler)

    logger.info("Bot started successfully! Running polling loop...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
