"""
ai_analyst.py -- AI Trade Analyst
Sends trade signals to Gemini (dev) or Claude (production)
and returns a clean BUY / HOLD / REJECT decision.

To swap Gemini -> Claude, change AI_PROVIDER in .env to "claude".
Only these ~5 lines below change. Everything else stays the same.
"""

import os
from google import genai
from google.genai import types

# -- Optional: import Claude only if needed --
# import anthropic


def analyze_trade(ticker: str, action: str, live_price: float, settings: dict) -> tuple[str, str]:
    """
    Ask the AI whether to execute a trade.

    Returns:
        (decision, reason)
        decision -> "BUY", "SELL", "HOLD", or "REJECT"
        reason   -> one sentence explanation
    """
    provider = settings.get("ai_provider", "gemini").lower()
    api_key  = settings.get("api_key", "").strip()

    # Fallback: load from environment variable if dashboard field is empty
    if not api_key:
        if provider == "gemini":
            api_key = os.getenv("GEMINI_API_KEY", "")
        elif provider == "claude":
            api_key = os.getenv("CLAUDE_API_KEY", "")

    if not api_key:
        return "HOLD", "No API key configured. Please set your AI API key in the dashboard or .env file."

    # Build the structured prompt
    prompt = _build_prompt(ticker, action, live_price, settings)

    try:
        if provider == "gemini":
            return _ask_gemini(api_key, prompt)
        elif provider == "claude":
            return _ask_claude(api_key, prompt)
        else:
            return "HOLD", f"Unknown AI provider '{provider}'."
    except Exception as e:
        err_msg = str(e).encode("ascii", errors="replace").decode("ascii")
        return "HOLD", f"AI error: {err_msg}"

def _build_prompt(ticker: str, action: str, live_price: float, settings: dict) -> str:
    """Build a clean, structured prompt for the AI."""

    max_buy  = settings.get("max_buy_price")
    min_sell = settings.get("min_sell_price")
    qty      = settings.get("quantity", 10)
    ai_copilot = settings.get("ai_copilot", True)

    # User rules section
    rules = []
    if max_buy and action == "BUY":
        rules.append(f"- Do NOT buy if the price is above ${max_buy:.2f}")
    if min_sell and action == "SELL":
        rules.append(f"- Do NOT sell if the price is below ${min_sell:.2f}")
    rules_text = "\n".join(rules) if rules else "- No price limits set."

    # News headlines section (if module enabled)
    news_text = ""
    if settings.get("news_module"):
        try:
            from modules.news_fetcher import get_headlines
            headlines = get_headlines(ticker)
            if headlines:
                news_text = "\nRECENT NEWS (top 3 headlines):\n" + "\n".join(
                    f"{i+1}. {h}" for i, h in enumerate(headlines)
                )
        except Exception:
            news_text = "\nRECENT NEWS: Unavailable (news module error)."

    if ai_copilot:
        instructions = """1. First, check if the trade violates the user's price rules. If yes, reply REJECT.
2. If the price rules are satisfied, apply your market judgment. Consider if this seems like a reasonable trade.
3. If you are uncertain or conditions seem unfavorable, reply HOLD.
4. Only reply BUY or SELL if the price rules are met AND the trade seems sound."""
    else:
        # Strict rules-only enforcement:
        instructions = f"""1. Check if the trade violates the user's price rules. If yes, reply REJECT.
2. If the price rules are met, you MUST approve the trade by replying {action}. Do NOT apply any extra market judgment or hold the trade."""

    prompt = f"""You are a disciplined stock trading assistant. Analyze the following trade signal and decide whether to execute it.

TRADE SIGNAL
------------
Stock:         {ticker}
Action:        {action}
Current Price: ${live_price:.2f}
Quantity:      {qty} shares

USER PRICE RULES
----------------
{rules_text}
{news_text}

YOUR INSTRUCTIONS
-----------------
{instructions}

Reply in EXACTLY this format (no extra text):
DECISION: BUY or SELL or HOLD or REJECT
REASON: One sentence explaining your decision."""

    return prompt


def _ask_gemini(api_key: str, prompt: str) -> tuple[str, str]:
    """Send prompt to Google Gemini and parse the response."""
    # Encode to ASCII-safe string to avoid Windows cp1252 encoding errors
    safe_prompt = prompt.encode("utf-8").decode("utf-8")
    client   = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=safe_prompt
    )
    return _parse_response(response.text)


def _ask_claude(api_key: str, prompt: str) -> tuple[str, str]:
    """
    Send prompt to Anthropic Claude and parse the response.
    Uncomment the anthropic import at the top when using this.
    """
    import anthropic
    client   = anthropic.Anthropic(api_key=api_key)
    message  = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=256,
        messages=[{"role": "user", "content": prompt}]
    )
    return _parse_response(message.content[0].text)


def _parse_response(text: str) -> tuple[str, str]:
    """Parse AI response into (decision, reason)."""
    decision = "HOLD"
    reason   = "Could not parse AI response."

    for line in text.strip().splitlines():
        line = line.strip()
        if line.upper().startswith("DECISION:"):
            raw = line.split(":", 1)[1].strip().upper()
            if raw in ("BUY", "SELL", "HOLD", "REJECT"):
                decision = raw
        elif line.upper().startswith("REASON:"):
            reason = line.split(":", 1)[1].strip()

    return decision, reason
