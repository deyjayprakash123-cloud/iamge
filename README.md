# 🎨 Telegram AI Image Generator Bot (OpenRouter & Render Ready)

A feature-rich, asynchronous Telegram Bot built with Python (`python-telegram-bot`) that generates high-quality images from text prompts using AI. Uses **OpenRouter (`google/gemini-2.5-flash-image`)** as the primary model and is pre-configured for 24/7 background worker hosting on **Render**.

---

## 🌟 Key Features

- **Primary Provider**: ⚡ **OpenRouter** (`google/gemini-2.5-flash-image`)
- **Fallback Providers Supported**:
  - 🌸 **Pollinations.ai** (100% Free fallback)
  - 🤖 **OpenAI DALL-E 3** (`OPENAI_API_KEY`)
  - 🤗 **Hugging Face Inference API** (`HF_TOKEN`)
  - ✨ **Google Gemini Native** (`GEMINI_API_KEY`)
- **Direct Prompt Chatting**: Simply text the bot any prompt to generate an image.
- **Render Ready**: Includes `render.yaml` and `Procfile` for 1-click background worker hosting on Render.
- **Access Control**: Optionally restrict usage to specific Telegram user or chat IDs.

---

## 🚀 Quick Start (Local Setup)

### 1. Clone & Install Dependencies

```bash
git clone <your-repository-url>
cd image
python -m venv venv

# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create a `.env` file from `.env.example`:

```env
TELEGRAM_BOT_TOKEN=your_bot_token_from_botfather
IMAGE_PROVIDER=openrouter
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=google/gemini-2.5-flash-image
ALLOWED_CHAT_IDS=
```

### 3. Run Locally

```bash
python bot.py
```

---

## ☁️ Deploying to Render (Step-by-Step)

### Step 1: Create your Telegram Bot Token
1. Open Telegram and search for `@BotFather`.
2. Send `/newbot` and copy your HTTP API Access Token (e.g. `7890123456:AA...`).

### Step 2: Push to GitHub
```bash
git init
git add .
git commit -m "Telegram Image Bot with OpenRouter Gemini 2.5 Flash Image"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/telegram-image-bot.git
git push -u origin main
```

### Step 3: Deploy on Render
1. Go to [Render.com](https://render.com) and log in.
2. Click **New +** $\rightarrow$ **Background Worker**.
3. Select your `telegram-image-bot` GitHub repository.
4. Set configuration:
   - **Name**: `telegram-image-bot`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python bot.py`
5. In **Environment Variables**, add:
   - `TELEGRAM_BOT_TOKEN`: `your_bot_token`
   - `IMAGE_PROVIDER`: `openrouter`
   - `OPENROUTER_API_KEY`: `sk-or-v1-...`
   - `OPENROUTER_MODEL`: `google/gemini-2.5-flash-image`
6. Click **Create Background Worker**.

Render will deploy your bot and run it 24/7!

---

## 📄 License
MIT License
