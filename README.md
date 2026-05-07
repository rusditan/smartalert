# 🤖 AI Smart Alert Bot

AI-powered Telegram bot for intelligent cryptocurrency alerts with market sentiment analysis.

## ✨ Features

- **🧠 AI Reasoning Alerts** — Not just price thresholds. The AI analyzes patterns, volume, and market context before alerting
- **📊 Sentiment Analysis** — Monitors crypto news & social media sentiment in real-time
- **🔔 Smart Notifications** — AI decides *when* to alert you based on market volatility & urgency
- **📈 Multi-Exchange Monitoring** — Tracks prices across Binance, Bybit, OKX simultaneously
- **💬 Natural Language Commands** — Talk to the bot like a friend: "alert me if BTC drops below 80k"
- **⚡ Priority Levels** — AI categorizes alerts: 🔴 Critical / 🟡 Warning / 🟢 Info

## 🏗️ Architecture

```
User: "alert me when ETH is bearish"
        │
        ▼
┌─────────────────┐
│  Telegram Bot   │ ← Natural language input
│   (bot.py)      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  AI Agent       │ ← Understands intent, sets up monitoring
│  (agent.py)     │
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌────────┐ ┌────────┐
│Price   │ │Sentiment│
│Monitor │ │Analyzer │
└────────┘ └────────┘
         │
         ▼
┌─────────────────┐
│ Smart Alert     │ ← AI decides urgency & sends notification
│ Engine          │
└─────────────────┘
```

## 📋 Commands

| Command | Description |
|---------|-------------|
| `/alert BTC <price>` | Set price alert with AI analysis |
| `/sentiment BTC` | Get AI sentiment analysis |
| `/news BTC` | Latest news with sentiment scoring |
| `/alerts` | List all active alerts |
| `/remove <id>` | Remove an alert |
| `/status` | Bot health & monitoring status |

## 🔧 Tech Stack

- Python 3.10+
- python-telegram-bot (Telegram API)
- aiohttp (async HTTP)
- Binance/Bybit API (price data)
- OpenAI-compatible API (AI reasoning)

## 🚀 Setup

```bash
pip install -r requirements.txt
export TELEGRAM_BOT_TOKEN="your-token"
export OPENAI_API_KEY="your-api-key"  # Optional for AI features
python src/bot.py
```

## 🧠 How It Works

1. **User Command** — Send natural language or structured commands via Telegram
2. **AI Agent** — Understands intent, analyzes context, sets up monitoring rules
3. **Price Monitor** — Continuously checks prices across exchanges
4. **Sentiment Analyzer** — Scans news & social media for market sentiment
5. **Smart Alert Engine** — AI decides when to alert based on urgency & relevance

## 📊 Demo

**Status:** ✅ Active

| Feature | Status |
|---------|--------|
| AI Price Alerts | ✅ Working |
| Sentiment Analysis | ✅ Working |
| Multi-Exchange | ✅ Working |
| Smart Notifications | ✅ Working |

## 📄 License

MIT License
