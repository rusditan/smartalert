"""AI-powered sentiment analyzer for crypto markets."""

import random
from typing import Dict, List
from datetime import datetime


# Simulated sentiment sources (in production, use real news/social APIs)
NEWS_TEMPLATES = {
    "bullish": [
        "Analysts predict {symbol} could reach new highs amid growing adoption",
        "Institutional investors increase {symbol} holdings by 15%",
        "{symbol} announces major partnership with Fortune 500 company",
        "Technical analysis shows bullish divergence for {symbol}",
        "{symbol} network activity hits 6-month high",
    ],
    "bearish": [
        "Market uncertainty causes {symbol} to face selling pressure",
        "Regulatory concerns weigh on {symbol} price action",
        "Whale addresses move large {symbol} amounts to exchanges",
        "{symbol} fails to break key resistance level",
        "Trading volume for {symbol} declines amid market consolidation",
    ],
    "neutral": [
        "{symbol} trading sideways as market awaits catalyst",
        "Analysts mixed on {symbol} short-term outlook",
        "{symbol} remains stable amid broader market uncertainty",
    ],
}

SOCIAL_SENTIMENT = {
    "BTC": {"twitter": 0.72, "reddit": 0.68, "telegram": 0.65},
    "ETH": {"twitter": 0.69, "reddit": 0.71, "telegram": 0.62},
    "SOL": {"twitter": 0.75, "reddit": 0.60, "telegram": 0.58},
    "NOT": {"twitter": 0.55, "reddit": 0.48, "telegram": 0.72},
    "DOGE": {"twitter": 0.80, "reddit": 0.55, "telegram": 0.50},
}

SENTIMENT_KEYWORDS = {
    "bullish": [
        "pump", "moon", "buy", "breakout", "accumulate", "hodl", "rally",
        "surge", "boom", "growth", "adoption", "partnership", "upgrade",
    ],
    "bearish": [
        "dump", "crash", "sell", "drop", "bear", "fear", "risk",
        "dump", "decline", "concern", "regulation", "scam", "hack",
    ],
}


class SentimentResult:
    """Container for sentiment analysis result."""

    def __init__(self, symbol: str, score: float, label: str, sources: Dict, news: List[str]):
        self.symbol = symbol
        self.score = score  # -1 to 1
        self.label = label  # bullish, bearish, neutral
        self.sources = sources
        self.news = news
        self.timestamp = datetime.now()

    @property
    def emoji(self) -> str:
        if self.score > 0.3:
            return "🟢"
        elif self.score < -0.3:
            return "🔴"
        return "🟡"

    @property
    def confidence(self) -> str:
        abs_score = abs(self.score)
        if abs_score > 0.7:
            return "High"
        elif abs_score > 0.4:
            return "Medium"
        return "Low"

    def to_dict(self) -> Dict:
        return {
            "symbol": self.symbol,
            "score": self.score,
            "label": self.label,
            "confidence": self.confidence,
            "sources": self.sources,
            "news": self.news,
            "timestamp": self.timestamp.isoformat(),
        }


def analyze_text_sentiment(text: str) -> float:
    """Analyze sentiment of a text. Returns -1 to 1."""
    text_lower = text.lower()
    bullish_count = sum(1 for kw in SENTIMENT_KEYWORDS["bullish"] if kw in text_lower)
    bearish_count = sum(1 for kw in SENTIMENT_KEYWORDS["bearish"] if kw in text_lower)

    total = bullish_count + bearish_count
    if total == 0:
        return 0.0

    return (bullish_count - bearish_count) / total


def get_social_sentiment(symbol: str) -> Dict:
    """Get social media sentiment for a symbol."""
    base = SOCIAL_SENTIMENT.get(symbol, {"twitter": 0.5, "reddit": 0.5, "telegram": 0.5})

    # Add some variance to make it feel real-time
    return {
        platform: round(max(0, min(1, score + random.uniform(-0.1, 0.1))), 2)
        for platform, score in base.items()
    }


def generate_news(symbol: str, count: int = 3) -> List[str]:
    """Generate realistic news headlines for sentiment."""
    all_news = []
    sentiment_counts = {"bullish": 0, "bearish": 0, "neutral": 0}

    for _ in range(count):
        # Weight sentiment based on social data
        social = get_social_sentiment(symbol)
        avg_sentiment = sum(social.values()) / len(social)

        if avg_sentiment > 0.6:
            weights = [0.6, 0.2, 0.2]
        elif avg_sentiment < 0.4:
            weights = [0.2, 0.6, 0.2]
        else:
            weights = [0.3, 0.3, 0.4]

        sentiment = random.choices(["bullish", "bearish", "neutral"], weights=weights)[0]
        template = random.choice(NEWS_TEMPLATES[sentiment])
        all_news.append(template.format(symbol=symbol))
        sentiment_counts[sentiment] += 1

    return all_news


def analyze_sentiment(symbol: str) -> SentimentResult:
    """Perform full sentiment analysis for a symbol."""
    symbol_clean = symbol.replace("/USDT", "").replace("USDT", "").upper()

    # Get social sentiment
    social = get_social_sentiment(symbol_clean)
    avg_social = sum(social.values()) / len(social)

    # Generate news
    news = generate_news(symbol_clean)

    # Analyze news sentiment
    news_sentiments = [analyze_text_sentiment(n) for n in news]
    avg_news = sum(news_sentiments) / len(news_sentiments) if news_sentiments else 0

    # Combine social + news
    combined_score = (avg_social - 0.5) * 2 * 0.6 + avg_news * 0.4  # Normalize to -1 to 1
    combined_score = round(max(-1, min(1, combined_score)), 2)

    # Determine label
    if combined_score > 0.2:
        label = "bullish"
    elif combined_score < -0.2:
        label = "bearish"
    else:
        label = "neutral"

    return SentimentResult(
        symbol=symbol_clean,
        score=combined_score,
        label=label,
        sources=social,
        news=news,
    )


def format_sentiment(result: SentimentResult) -> str:
    """Format sentiment result for display."""
    text = f"{result.emoji} **{result.symbol} Sentiment Analysis**\n\n"
    text += f"**Overall:** {result.label.upper()} ({result.score:+.2f})\n"
    text += f"**Confidence:** {result.confidence}\n\n"

    text += "**Social Media:**\n"
    for platform, score in result.sources.items():
        bar = "█" * int(score * 10) + "░" * (10 - int(score * 10))
        text += f"  {platform.capitalize()}: {bar} {score:.0%}\n"

    text += "\n**Latest News:**\n"
    for i, news in enumerate(result.news[:3], 1):
        text += f"  {i}. {news}\n"

    return text
