# 🔓 Uncensored Multimodal AI Assistant for Everyone (Telegram Bot)

A powerful, open, and unrestricted Multimodal AI Telegram Bot powered by **OpenRouter** and default model **`google/gemma-4-26b-a4b-it:free`**. Accepts **Text Prompts**, **Images**, and **Audio / Voice Notes** with direct, uncensored responses. Pre-configured for 24/7 hosting on **Render**.

---

## 🌟 Features

- 🔓 **Uncensored & Unrestricted**: Direct, intelligent, candid answers to any prompt without preachy disclaimers.
- 💬 **Text Processing**: Answer questions, code, brainstorm, write stories, or chat naturally.
- 🖼️ **Vision Support**: Send photos or images to get detailed analysis, OCR, or visual answers.
- 🎙️ **Voice & Audio Notes**: Record voice messages or send audio files for direct processing.
- 🧠 **Context Memory**: Remembers conversation context per user. Use `/clear` to start a new topic.
- ☁️ **Render Ready**: Includes `render.yaml` and `Procfile` for free 24/7 background worker hosting.

---

## 🚀 Quick Start (Local Setup)

### 1. Install Dependencies

```bash
git clone https://github.com/deyjayprakash123-cloud/iamge.git
cd image
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create `.env` file:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_from_botfather
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=google/gemma-4-26b-a4b-it:free
ALLOWED_CHAT_IDS=
```

### 3. Run Locally

```bash
python bot.py
```

---

## ☁️ Render Deployment

1. Go to [Render.com](https://render.com) $\rightarrow$ **New +** $\rightarrow$ **Background Worker**.
2. Connect your GitHub repository `deyjayprakash123-cloud/iamge`.
3. Set configuration:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python bot.py`
4. Add **Environment Variables**:
   - `TELEGRAM_BOT_TOKEN`: `(your token from @BotFather)`
   - `OPENROUTER_API_KEY`: `(your OpenRouter API Key)`
   - `OPENROUTER_MODEL`: `google/gemma-4-26b-a4b-it:free`
5. Click **Create Background Worker**.
