#!/usr/bin/env python3
"""AI Smart Alert Bot - Telegram bot for intelligent crypto alerts."""

import asyncio
import logging
import os
import sys

# Add parent to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from telegram import Update, BotCommand
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from src.agent import SmartAlertAgent

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Initialize AI Agent
agent = SmartAlertAgent()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send welcome message."""
    user = update.effective_user
    welcome = f"""
🤖 **AI Smart Alert Bot**

Halo {user.first_name}! Gw adalah AI-powered crypto alert bot.

**Yang bisa gw lakuin:**
🔔 Smart Price Alerts — AI analisis sebelum alert
📊 Sentiment Analysis — Real-time market sentiment
📰 Crypto News — Berita terbaru dengan AI scoring
📈 Multi-Exchange — Harga dari Binance, Bybit, OKX

**Commands:**
/alert BTC below 80000 — Set price alert
/price BTC — Cek harga real-time
/sentiment BTC — AI sentiment analysis
/news BTC — Latest news + sentiment
/alerts — List active alerts
/remove <id> — Hapus alert
/status — Bot status

**Natural Language juga bisa:**
"alert me when ETH drops below 3000"
"kasih tau gw kalo BTC naik ke 100000"

Gas coba! 🚀
"""
    await update.message.reply_text(welcome, parse_mode="Markdown")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle text messages (natural language)."""
    user_id = update.effective_user.id
    text = update.message.text

    await update.message.chat.send_action("typing")

    result = await agent.process_command(user_id, text)
    await update.message.reply_text(result, parse_mode="Markdown")


async def cmd_alert(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /alert command."""
    user_id = update.effective_user.id
    text = " ".join(context.args) if context.args else ""

    if not text:
        await update.message.reply_text(
            " Format: /alert BTC below 80000\n"
            " Atau: alert me when ETH drops below 3000",
            parse_mode="Markdown",
        )
        return

    result = await agent.process_command(user_id, f"/alert {text}")
    await update.message.reply_text(result, parse_mode="Markdown")


async def cmd_price(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /price command."""
    if not context.args:
        await update.message.reply_text("Format: /price BTC")
        return

    symbol = context.args[0].upper()
    result = await agent.get_price(symbol)
    await update.message.reply_text(result, parse_mode="Markdown")


async def cmd_sentiment(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /sentiment command."""
    if not context.args:
        await update.message.reply_text("Format: /sentiment BTC")
        return

    symbol = context.args[0].upper()
    result = await agent.get_sentiment(symbol)
    await update.message.reply_text(result, parse_mode="Markdown")


async def cmd_news(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /news command."""
    if not context.args:
        await update.message.reply_text("Format: /news BTC")
        return

    symbol = context.args[0].upper()
    from src.sentiment import analyze_sentiment, format_sentiment
    sentiment = analyze_sentiment(symbol)
    await update.message.reply_text(format_sentiment(sentiment), parse_mode="Markdown")


async def cmd_alerts(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /alerts command."""
    user_id = update.effective_user.id
    result = agent.list_alerts(user_id)
    await update.message.reply_text(result, parse_mode="Markdown")


async def cmd_remove(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /remove command."""
    user_id = update.effective_user.id

    if not context.args:
        await update.message.reply_text("Format: /remove <alert_id>")
        return

    alert_id = context.args[0]
    result = agent.remove_alert(user_id, alert_id)
    await update.message.reply_text(result, parse_mode="Markdown")


async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /status command."""
    result = agent.get_status()
    await update.message.reply_text(result, parse_mode="Markdown")


async def post_init(application: Application) -> None:
    """Post-initialization: set commands and start alert checker."""
    await application.bot.set_my_commands([
        BotCommand("alert", "Set price alert"),
        BotCommand("price", "Check current price"),
        BotCommand("sentiment", "AI sentiment analysis"),
        BotCommand("news", "Latest crypto news"),
        BotCommand("alerts", "List active alerts"),
        BotCommand("remove", "Remove an alert"),
        BotCommand("status", "Bot status"),
    ])

    # Start alert checker loop
    async def alert_checker():
        while True:
            try:
                notifications = await agent.check_all_alerts()
                for notification in notifications:
                    logger.info(f"Alert triggered: {notification}")
            except Exception as e:
                logger.error(f"Alert checker error: {e}")
            await asyncio.sleep(30)

    application.create_task(alert_checker())
    logger.info("🤖 AI Smart Alert Bot started!")


def main() -> None:
    """Start the bot."""
    token = os.environ.get("TELEGRAM_BOT_TOKEN")

    if not token:
        print("❌ Set TELEGRAM_BOT_TOKEN environment variable!")
        print("   export TELEGRAM_BOT_TOKEN='your-token-here'")
        sys.exit(1)

    application = (
        Application.builder()
        .token(token)
        .post_init(post_init)
        .build()
    )

    # Register handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", start))
    application.add_handler(CommandHandler("alert", cmd_alert))
    application.add_handler(CommandHandler("price", cmd_price))
    application.add_handler(CommandHandler("sentiment", cmd_sentiment))
    application.add_handler(CommandHandler("news", cmd_news))
    application.add_handler(CommandHandler("alerts", cmd_alerts))
    application.add_handler(CommandHandler("remove", cmd_remove))
    application.add_handler(CommandHandler("status", cmd_status))

    # Natural language handler
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    print("🤖 AI Smart Alert Bot starting...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
