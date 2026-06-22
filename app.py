"""
app.py — TradePilot Flask Server
Serves the dashboard, holds bot settings in memory,
and receives TradingView webhooks.
"""

import json
import os
import queue
import threading
import time
from flask import Flask, render_template, request, jsonify, Response
from dotenv import load_dotenv

from ai_analyst import analyze_trade
from broker import place_order, get_current_price

load_dotenv()

app = Flask(__name__)

def get_env_or_default(key, default=""):
    val = os.getenv(key, default)
    if not val or "your_" in val.lower() or "_here" in val.lower():
        return ""
    return val

# ── Global bot settings (updated from dashboard) ──
settings = {
    "ai_provider":   os.getenv("AI_PROVIDER", "gemini"),
    "api_key":       get_env_or_default("GEMINI_API_KEY") if os.getenv("AI_PROVIDER", "gemini") == "gemini" else get_env_or_default("CLAUDE_API_KEY"),
    "max_buy_price":  None,
    "min_sell_price": None,
    "quantity":       10,
    "ai_copilot":     True,
    "news_module":    os.getenv("NEWS_MODULE_ENABLED", "false").lower() == "true",
    "alpaca_key":     get_env_or_default("ALPACA_API_KEY"),
    "alpaca_secret":  get_env_or_default("ALPACA_SECRET_KEY"),
    "paper_mode":     "paper" in os.getenv("ALPACA_BASE_URL", "https://paper-api.alpaca.markets").lower(),
}

# ── Log event queue for Server-Sent Events ──
log_queue = queue.Queue()

def emit_log(level: str, message: str):
    """Push a log entry to all connected SSE clients."""
    log_queue.put({"type": "log", "level": level, "message": message})
    print(f"[{level.upper()}] {message}", flush=True)



# ── Routes ────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/settings", methods=["GET"])
def get_settings():
    """Retrieve current settings, masking sensitive keys for safety."""
    masked_settings = dict(settings)
    if masked_settings.get("api_key"):
        masked_settings["api_key"] = masked_settings["api_key"][:6] + "..." + masked_settings["api_key"][-4:] if len(masked_settings["api_key"]) > 10 else "***"
    if masked_settings.get("alpaca_key"):
        masked_settings["alpaca_key"] = masked_settings["alpaca_key"][:6] + "..." + masked_settings["alpaca_key"][-4:] if len(masked_settings["alpaca_key"]) > 10 else "***"
    if masked_settings.get("alpaca_secret"):
        masked_settings["alpaca_secret"] = "***"
    return jsonify(masked_settings)


@app.route("/settings", methods=["POST"])
def update_settings():
    """Save settings sent from the dashboard form."""
    global settings
    data = request.get_json()
    if not data:
        return jsonify({"ok": False, "error": "No data received"}), 400
    
    # Do not overwrite actual keys with masked ones from frontend
    for key in ["api_key", "alpaca_key", "alpaca_secret"]:
        if data.get(key) and ("..." in data[key] or data[key] == "***"):
            data[key] = settings.get(key, "")

    settings.update(data)
    emit_log("info", "Settings updated from dashboard.")
    return jsonify({"ok": True})


@app.route("/webhook", methods=["POST"])
def tradingview_webhook():
    """
    Receives alerts from TradingView Pine Script.
    Expected JSON payload:
      {
        "ticker":  "AAPL",
        "action":  "BUY",   <- or "SELL"
        "price":   148.50
      }
    """
    payload = request.get_json(silent=True)
    if not payload:
        emit_log("error", "Received empty or invalid webhook payload.")
        return jsonify({"ok": False, "error": "Invalid payload"}), 400

    ticker = payload.get("ticker", "UNKNOWN").upper()
    action = payload.get("action", "").upper()
    price  = payload.get("price")

    emit_log("info", f"Signal received — {action} {ticker} @ ${price}")

    if action not in ("BUY", "SELL"):
        emit_log("error", f"Unknown action '{action}'. Must be BUY or SELL.")
        return jsonify({"ok": False, "error": "Action must be BUY or SELL"}), 400

    # Run trade pipeline in background so webhook response is fast
    thread = threading.Thread(
        target=process_trade,
        args=(ticker, action, price, dict(settings)),
        daemon=True
    )
    thread.start()

    return jsonify({"ok": True, "message": "Signal received, processing…"})


@app.route("/stream")
def stream():
    """Server-Sent Events endpoint — streams logs to the dashboard in real time."""
    def event_generator():
        yield "data: " + json.dumps({"type": "status", "online": True}) + "\n\n"
        while True:
            try:
                event = log_queue.get(timeout=20)
                yield "data: " + json.dumps(event) + "\n\n"
            except queue.Empty:
                # Send heartbeat to keep connection alive
                yield "data: " + json.dumps({"type": "ping"}) + "\n\n"

    return Response(event_generator(), mimetype="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


# ── Trade Pipeline ─────────────────────────────────────────

def process_trade(ticker: str, action: str, signal_price, current_settings: dict):
    """
    Full pipeline:
      1. Get current live price from broker
      2. Ask AI to analyze the trade
      3. Execute if AI says BUY/SELL
    """
    try:
        # Step 1: Get current price
        live_price = get_current_price(ticker, current_settings)
        if live_price is None:
            live_price = signal_price  # Fallback to signal price
        emit_log("info", f"Live price for {ticker}: ${live_price}")

        # Step 2: Ask AI
        emit_log("info", f"Asking AI to analyze {action} {ticker}…")
        decision, reason = analyze_trade(
            ticker=ticker,
            action=action,
            live_price=live_price,
            settings=current_settings
        )
        emit_log(decision.lower(), f"AI Decision: {decision} — {reason}")

        # Step 3: Execute if approved
        if decision in ("BUY", "SELL"):
            qty = current_settings.get("quantity", 10)
            success, msg = place_order(ticker, action, qty, current_settings)
            if success:
                emit_log(decision.lower(), f"Order placed — {action} {qty}x {ticker}. {msg}")
            else:
                emit_log("error", f"Order failed — {msg}")
        else:
            emit_log(decision.lower(), f"Trade skipped — {reason}")

    except Exception as e:
        emit_log("error", f"Pipeline error for {ticker}: {str(e)}")


# ── Entry Point ────────────────────────────────────────────

if __name__ == "__main__":
    print("\n[TradePilot] Bot server starting...")
    print("   Dashboard --> http://localhost:5000")
    print("   Webhook   --> http://localhost:5000/webhook\n")
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)
