# 🤖 Multimodal AI Assistant Telegram Bot

A powerful Multimodal AI Telegram Bot powered by **OpenRouter** and model **`google/gemma-4-26b-a4b-it:free`**.

⚡ **Powered and Developed by Jayaprakash**  
👤 **Developer Contact**: `@aerox_eco`

---

## 🌟 Features

- ⚡ **Developer Credit**: Developed by Jayaprakash.
- 💬 **Text Processing**: Answer questions, code, write stories, or chat naturally.
- 🖼️ **Vision Support**: Send photos or images to get detailed analysis and answers.
- 🎙️ **Voice & Audio Notes**: Record voice messages or send audio files for direct processing.
- ⚠️ **API Limit Handling**: Friendly contact message to `@aerox_eco` if API limits occur.
- 🧠 **Context Memory**: Remembers conversation context per user (`/clear` to reset).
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
TELEGRAM_BOT_TOKEN=8865192616:AAElc2g2bDHBzj83aCHR6-tqBmhJGAJOdnk
OPENROUTER_API_KEY=sk-or-v1-...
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
   - `TELEGRAM_BOT_TOKEN`: `8865192616:AAElc2g2bDHBzj83aCHR6-tqBmhJGAJOdnk`
   - `OPENROUTER_API_KEY`: `sk-or-v1-...`
   - `OPENROUTER_MODEL`: `google/gemma-4-26b-a4b-it:free`
5. Click **Create Background Worker**.
