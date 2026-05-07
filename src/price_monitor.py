"""Multi-exchange price monitor module."""

import asyncio
import aiohttp
from typing import Dict, Optional
from datetime import datetime


EXCHANGES = {
    "binance": {
        "url": "https://api.binance.com/api/v3/ticker/24hr",
        "parse": lambda data, sym: next(
            (d for d in data if d["symbol"] == sym.replace("/", "")), None
        ),
    },
    "bybit": {
        "url": "https://api.bybit.com/v5/market/tickers",
        "params": lambda sym: {"category": "spot", "symbol": sym.replace("/", "")},
        "parse": lambda data, sym: data["result"]["list"][0]
        if data["result"]["list"]
        else None,
    },
    "okx": {
        "url": "https://www.okx.com/api/v5/market/ticker",
        "params": lambda sym: {"instId": f"{sym.replace('/', '-')}-SWAP"},
        "parse": lambda data, sym: data["data"][0] if data["data"] else None,
    },
}

POPULAR_SYMBOLS = [
    "BTC/USDT", "ETH/USDT", "BNB/USDT", "SOL/USDT", "XRP/USDT",
    "ADA/USDT", "DOGE/USDT", "DOT/USDT", "NOT/USDT", "AVAX/USDT",
]

CACHE: Dict = {}
CACHE_TTL = 30  # seconds


async def fetch_price(session, symbol: str, exchange: str = "binance") -> Optional[Dict]:
    """Fetch current price from exchange."""
    cache_key = f"{exchange}:{symbol}"
    now = datetime.now().timestamp()

    # Check cache
    if cache_key in CACHE:
        cached = CACHE[cache_key]
        if now - cached["ts"] < CACHE_TTL:
            return cached["data"]

    config = EXCHANGES.get(exchange)
    if not config:
        return None

    try:
        params = config.get("params", lambda s: {})(symbol)
        async with session.get(config["url"], params=params, timeout=aiohttp.ClientTimeout(total=5)) as resp:
            if resp.status == 200:
                data = await resp.json()
                parsed = config["parse"](data, symbol)
                if parsed:
                    result = {
                        "symbol": symbol,
                        "exchange": exchange,
                        "price": float(parsed.get("lastPrice", parsed.get("lastPrice", 0))),
                        "change_24h": float(parsed.get("priceChangePercent", parsed.get("priceChangePct", 0))),
                        "volume_24h": float(parsed.get("volume", parsed.get("turnover24h", 0))),
                    }
                    CACHE[cache_key] = {"data": result, "ts": now}
                    return result
    except Exception as e:
        print(f"Error fetching {symbol} from {exchange}: {e}")

    return None


async def get_multi_exchange_price(symbol: str) -> Dict:
    """Get price from multiple exchanges and return aggregated data."""
    async with aiohttp.ClientSession() as session:
        tasks = [
            fetch_price(session, symbol, "binance"),
            fetch_price(session, symbol, "bybit"),
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        prices = [r for r in results if isinstance(r, dict) and r.get("price")]

        if not prices:
            return {"symbol": symbol, "error": "No data available"}

        avg_price = sum(p["price"] for p in prices) / len(prices)
        return {
            "symbol": symbol,
            "prices": prices,
            "avg_price": round(avg_price, 8),
            "exchanges": len(prices),
            "spread": round((max(p["price"] for p in prices) - min(p["price"] for p in prices)) / avg_price * 100, 3),
        }


async def get_top_movers(limit: int = 5) -> list:
    """Get top gaining symbols."""
    async with aiohttp.ClientSession() as session:
        url = "https://api.binance.com/api/v3/ticker/24hr"
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            if resp.status == 200:
                data = await resp.json()
                usdt_pairs = [d for d in data if d["symbol"].endswith("USDT")]
                sorted_data = sorted(usdt_pairs, key=lambda x: float(x["priceChangePercent"]), reverse=True)
                return [
                    {
                        "symbol": item["symbol"],
                        "price": float(item["lastPrice"]),
                        "change_24h": float(item["priceChangePercent"]),
                        "volume": float(item["quoteVolume"]),
                    }
                    for item in sorted_data[:limit]
                ]
    return []


async def check_price_alert(current_price: float, alert_price: float, direction: str) -> bool:
    """Check if alert condition is met."""
    if direction == "above":
        return current_price >= alert_price
    elif direction == "below":
        return current_price <= alert_price
    return False


def format_price(price: float) -> str:
    """Format price with appropriate decimal places."""
    if price >= 1000:
        return f"${price:,.2f}"
    elif price >= 1:
        return f"${price:.4f}"
    else:
        return f"${price:.8f}"


def format_change(change: float) -> str:
    """Format 24h change with emoji."""
    if change > 0:
        return f"🟢 +{change:.2f}%"
    elif change < 0:
        return f"🔴 {change:.2f}%"
    return "⚪ 0.00%"
