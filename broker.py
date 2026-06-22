"""
broker.py — Alpaca Broker Connector
Places paper (or live) trades via Alpaca API.
"""

import os
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockLatestQuoteRequest


def _get_client(settings: dict) -> TradingClient:
    """Create an Alpaca trading client from current settings."""
    api_key    = settings.get("alpaca_key", "") or os.getenv("ALPACA_API_KEY", "")
    secret_key = settings.get("alpaca_secret", "") or os.getenv("ALPACA_SECRET_KEY", "")
    paper      = settings.get("paper_mode", True)

    return TradingClient(api_key, secret_key, paper=paper)


def get_current_price(ticker: str, settings: dict) -> float | None:
    """Fetch the latest ask price for a ticker from Alpaca market data."""
    try:
        api_key    = settings.get("alpaca_key", "") or os.getenv("ALPACA_API_KEY", "")
        secret_key = settings.get("alpaca_secret", "") or os.getenv("ALPACA_SECRET_KEY", "")

        # Check if keys are missing or placeholder
        if not api_key or "your_" in api_key.lower() or "_here" in api_key.lower():
            import random
            mock_prices = {"AAPL": 150.0, "TSLA": 200.0, "MSFT": 420.0}
            price = mock_prices.get(ticker.upper(), 100.0) + round(random.uniform(-5, 5), 2)
            print(f"[BROKER] No Alpaca credentials set. Running in MOCK mode. Mock price for {ticker}: ${price:.2f}", flush=True)
            return price

        data_client = StockHistoricalDataClient(api_key, secret_key)
        req         = StockLatestQuoteRequest(symbol_or_symbols=ticker)
        quote       = data_client.get_stock_latest_quote(req)
        return float(quote[ticker].ask_price)
    except Exception as e:
        print(f"[BROKER] Could not fetch price for {ticker}: {e}", flush=True)
        return None


def place_order(ticker: str, action: str, quantity: int, settings: dict) -> tuple[bool, str]:
    """
    Place a market order on Alpaca.

    Returns:
        (success: bool, message: str)
    """
    try:
        api_key    = settings.get("alpaca_key", "") or os.getenv("ALPACA_API_KEY", "")
        secret_key = settings.get("alpaca_secret", "") or os.getenv("ALPACA_SECRET_KEY", "")

        # Check if keys are missing or placeholder
        if not api_key or "your_" in api_key.lower() or "_here" in api_key.lower():
            import uuid
            mock_id = str(uuid.uuid4())
            print(f"[BROKER] No Alpaca credentials set. Mocking order placement ({action} {quantity}x {ticker}).", flush=True)
            return True, f"[MOCK] Mock order ID {mock_id} submitted successfully."

        client = _get_client(settings)

        side = OrderSide.BUY if action.upper() == "BUY" else OrderSide.SELL

        order_req = MarketOrderRequest(
            symbol        = ticker,
            qty           = quantity,
            side          = side,
            time_in_force = TimeInForce.DAY,    # Day order (cancels at market close)
            extended_hours = True,              # ← Pre-market & after-hours support
        )

        order = client.submit_order(order_data=order_req)
        mode  = "PAPER" if settings.get("paper_mode", True) else "LIVE"
        return True, f"[{mode}] Order ID {order.id} submitted successfully."

    except Exception as e:
        return False, str(e)
