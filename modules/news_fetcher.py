"""
modules/news_fetcher.py — Optional News Analysis Module
Fetches the 3 most recent stock news headlines from Alpha Vantage.

ACTIVATION: In .env, set:
  NEWS_MODULE_ENABLED=true
  ALPHA_VANTAGE_KEY=your_key_here

Get a FREE key at: https://www.alphavantage.co/support/#api-key
"""

import os
import requests


def get_headlines(ticker: str) -> list[str]:
    """
    Fetch up to 3 recent news headlines for a stock ticker.

    Returns:
        List of headline strings. Empty list if unavailable.
    """
    api_key = os.getenv("ALPHA_VANTAGE_KEY", "")
    if not api_key:
        return []

    try:
        url = "https://www.alphavantage.co/query"
        params = {
            "function": "NEWS_SENTIMENT",
            "tickers":  ticker,
            "limit":    3,
            "apikey":   api_key,
        }
        response = requests.get(url, params=params, timeout=5)
        data     = response.json()

        feed = data.get("feed", [])
        headlines = []
        for item in feed[:3]:
            title     = item.get("title", "")
            sentiment = item.get("overall_sentiment_label", "Neutral")
            headlines.append(f"{title} [{sentiment}]")

        return headlines

    except Exception as e:
        print(f"[NEWS MODULE] Failed to fetch headlines for {ticker}: {e}")
        return []
