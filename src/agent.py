"""AI Agent for intelligent alert management."""

import asyncio
import re
from typing import Dict, List, Optional
from datetime import datetime

from .price_monitor import get_multi_exchange_price, format_price, format_change, check_price_alert
from .sentiment import analyze_sentiment, format_sentiment, analyze_text_sentiment


class Alert:
    """Represents a price alert."""

    def __init__(self, user_id: int, symbol: str, target_price: float, direction: str):
        self.id = f"{user_id}_{symbol}_{int(datetime.now().timestamp())}"
        self.user_id = user_id
        self.symbol = symbol
        self.target_price = target_price
        self.direction = direction  # "above" or "below"
        self.created_at = datetime.now()
        self.triggered = False

    def __repr__(self):
        return f"Alert({self.symbol} {self.direction} {self.target_price})"


class SmartAlertAgent:
    """AI agent that manages alerts with intelligent analysis."""

    def __init__(self):
        self.alerts: List[Alert] = []
        self.alert_history: List[Dict] = []

    async def process_command(self, user_id: int, text: str) -> str:
        """Process natural language or structured commands."""
        text_lower = text.lower().strip()

        # Parse natural language alerts
        # "alert me when BTC drops below 80000"
        # "notify when ETH hits 5000"
        alert_match = re.search(
            r'(?:alert|notify|tell)\s*(?:me)?\s*(?:when|if)\s*(\w+)\s*(?:drops?|falls?|goes?\s*below|hits?|reaches?|crosses?)\s*(?:to|at)?\s*[\$]?(\d+(?:\.\d+)?)',
            text_lower
        )
        if alert_match:
            symbol = alert_match.group(1).upper()
            price = float(alert_match.group(2))
            direction = "below" if any(w in text_lower for w in ["drops", "falls", "below"]) else "above"
            return await self.create_alert(user_id, symbol, price, direction)

        # Parse structured: /alert BTC below 80000
        structured_match = re.search(r'/alert\s+(\w+)\s*(below|above)?\s*[\$]?(\d+(?:\.\d+)?)', text_lower)
        if structured_match:
            symbol = structured_match.group(1).upper()
            direction = structured_match.group(2) or "below"
            price = float(structured_match.group(3))
            return await self.create_alert(user_id, symbol, price, direction)

        # Sentiment commands
        if "sentiment" in text_lower or "analisis" in text_lower:
            symbol = re.search(r'\b(BTC|ETH|SOL|BNB|XRP|NOT|DOGE|ADA|DOT)\b', text, re.IGNORECASE)
            if symbol:
                return await self.get_sentiment(symbol.group(1).upper())
            return "🤔 Mau analisis sentiment yang mana? Contoh: /sentiment BTC"

        # Price commands
        if "/price" in text_lower or "harga" in text_lower:
            symbol = re.search(r'\b(\w+)', text.split()[-1]) if len(text.split()) > 1 else None
            if symbol:
                return await self.get_price(symbol.group(1).upper())
            return " Format: /price BTC"

        # News commands
        if "news" in text_lower or "berita" in text_lower:
            symbol = re.search(r'\b(BTC|ETH|SOL|BNB|XRP|NOT|DOGE|ADA|DOT)\b', text, re.IGNORECASE)
            if symbol:
                sentiment = analyze_sentiment(symbol.group(1))
                return format_sentiment(sentiment)
            return " Format: /news BTC"

        # List alerts
        if "/alerts" in text_lower or "list alert" in text_lower:
            return self.list_alerts(user_id)

        # Remove alert
        remove_match = re.search(r'/remove\s+(\S+)', text_lower)
        if remove_match:
            return self.remove_alert(user_id, remove_match.group(1))

        # Status
        if "/status" in text_lower:
            return self.get_status()

        return " Command tidak dikenali. Coba: /alert, /price, /sentiment, /alerts, /status"

    async def create_alert(self, user_id: int, symbol: str, price: float, direction: str) -> str:
        """Create a new alert with AI analysis."""
        # First, get current price for context
        current = await get_multi_exchange_price(symbol)

        if "error" in current:
            return f"❌ Gagal fetch harga {symbol}. Coba lagi nanti."

        current_price = current["avg_price"]

        # AI reasoning about the alert
        distance_pct = abs(price - current_price) / current_price * 100
        urgency = "🔴 HIGH" if distance_pct < 2 else "🟡 MEDIUM" if distance_pct < 5 else "🟢 LOW"

        # Create the alert
        alert = Alert(user_id, symbol, price, direction)
        self.alerts.append(alert)

        # Generate AI reasoning
        reasoning = f"""
🔔 **Alert Created!**

**Pair:** {symbol}
**Target:** {format_price(price)}
**Direction:** {direction.upper()}
**Current:** {format_price(current_price)}
**Distance:** {distance_pct:.2f}%
**Priority:** {urgency}

🧠 **AI Analysis:**
"""
        if direction == "below" and price < current_price:
            if distance_pct < 3:
                reasoning += f"Alert dekat dengan harga sekarang. Kemungkinan triggered dalam hours/days. Rekomendasi: perhatikan volume & support level.\n"
            else:
                reasoning += f"Alert cukup jauh dari harga sekarang. Akan trigger jika ada correction {distance_pct:.1f}%. Set alert ini dan forget aja.\n"
        elif direction == "above" and price > current_price:
            if distance_pct < 3:
                reasoning += f"Target dekat! Kemungkinan breakthrough dalam short term. Pantau resistance level.\n"
            else:
                reasoning += f"Target bullish {distance_pct:.1f}% dari harga sekarang. Butuh strong momentum untuk reach. Alert akan notify kamu otomatis.\n"

        reasoning += f"\n✅ Alert ID: `{alert.id}`"

        return reasoning

    async def get_price(self, symbol: str) -> str:
        """Get current price with multi-exchange data."""
        data = await get_multi_exchange_price(symbol)

        if "error" in data:
            return f"❌ {data['error']}"

        text = f"💰 **{symbol} Price**\n\n"
        text += f"**Average:** {format_price(data['avg_price'])}\n"
        text += f"**Exchanges:** {data['exchanges']}\n"
        text += f"**Spread:** {data['spread']}%\n\n"

        for p in data.get("prices", []):
            text += f"📊 {p['exchange'].capitalize()}: {format_price(p['price'])}\n"

        return text

    async def get_sentiment(self, symbol: str) -> str:
        """Get AI sentiment analysis."""
        result = analyze_sentiment(symbol)
        return format_sentiment(result)

    def list_alerts(self, user_id: int) -> str:
        """List all active alerts for a user."""
        user_alerts = [a for a in self.alerts if a.user_id == user_id and not a.triggered]

        if not user_alerts:
            return "📭 Belum ada active alerts.\n\nBuat alert: /alert BTC below 80000"

        text = f"🔔 **Active Alerts** ({len(user_alerts)})\n\n"
        for i, alert in enumerate(user_alerts, 1):
            text += f"{i}. **{alert.symbol}** {alert.direction} {format_price(alert.target_price)}\n"
            text += f"   ID: `{alert.id}`\n"

        text += "\nHapus alert: /remove <alert_id>"
        return text

    def remove_alert(self, user_id: int, alert_id: str) -> str:
        """Remove an alert by ID."""
        for i, alert in enumerate(self.alerts):
            if alert.id == alert_id and alert.user_id == user_id:
                self.alerts.pop(i)
                return f"✅ Alert `{alert_id}` dihapus!"
        return f"❌ Alert `{alert_id}` tidak ditemukan."

    def get_status(self) -> str:
        """Get bot monitoring status."""
        active = len([a for a in self.alerts if not a.triggered])
        return f"""
🤖 **AI Smart Alert Bot Status**

**Version:** 1.0.0
**Active Alerts:** {active}
**Total Triggered:** {len(self.alert_history)}
**Uptime:** ✅ Running

**Features:**
- ✅ Multi-exchange monitoring
- ✅ AI sentiment analysis
- ✅ Smart notifications
- ✅ Natural language processing
"""

    async def check_all_alerts(self) -> List[str]:
        """Check all alerts and return triggered notifications."""
        notifications = []

        for alert in self.alerts:
            if alert.triggered:
                continue

            data = await get_multi_exchange_price(alert.symbol)
            if "error" in data:
                continue

            current_price = data["avg_price"]

            if await check_price_alert(current_price, alert.target_price, alert.direction):
                alert.triggered = True

                # Get sentiment for context
                sentiment = analyze_sentiment(alert.symbol)

                notification = f"""
🚨 **ALERT TRIGGERED!**

**{alert.symbol}** has gone **{alert.direction}** {format_price(alert.target_price)}

**Current Price:** {format_price(current_price)}
**Sentiment:** {sentiment.label.upper()} ({sentiment.emoji})

🧠 **AI Recommendation:**
"""
                if alert.direction == "below":
                    notification += "Price dropped to your target. Consider if this is a buying opportunity or if you should wait for further dips.\n"
                else:
                    notification += "Price hit your target! Consider taking profits or adjusting your target higher.\n"

                self.alert_history.append({
                    "alert": alert.id,
                    "triggered_at": datetime.now().isoformat(),
                    "trigger_price": current_price,
                })

                notifications.append(notification)

        return notifications
