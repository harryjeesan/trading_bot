# TradePilot — Complete Hand-off Documentation & Guide

Welcome to the **TradePilot** AI Stock Trading Bot documentation. This guide contains everything you and your client need to run, test, customize, and connect the bot to TradingView and Alpaca.

---

## 1. Project Overview

TradePilot is an automated stock trading bot that receives buy/sell alerts from TradingView via webhooks, passes them through customizable pricing rules and optional AI judgment, and places orders on Alpaca.

### File Structure
| File | Description |
|---|---|
| [app.py](file:///d:/leif%20projects/n8n/trading_bot/app.py) | Main Flask server, webhook endpoint, and SSE log streaming. |
| [ai_analyst.py](file:///d:/leif%20projects/n8n/trading_bot/ai_analyst.py) | Gemini & Claude integrations with prompt instructions. |
| [broker.py](file:///d:/leif%20projects/n8n/trading_bot/broker.py) | Alpaca Broker API connector (supports live/paper execution + Mock Mode). |
| [templates/index.html](file:///d:/leif%20projects/n8n/trading_bot/templates/index.html) | Premium dark-mode dashboard UI. |
| [static/style.css](file:///d:/leif%20projects/n8n/trading_bot/static/style.css) | Custom glassmorphism design styling. |
| [static/app.js](file:///d:/leif%20projects/n8n/trading_bot/static/app.js) | Handles settings updates, form load, and real-time logs. |
| [.env](file:///d:/leif%20projects/n8n/trading_bot/.env) | System environment variables (keys, provider selection). |
| [test_signal.py](file:///d:/leif%20projects/n8n/trading_bot/test_signal.py) | Interactive simulator to test different alert cases. |

---

## 2. Configuration (`.env` file)

Open the [.env](file:///d:/leif%20projects/n8n/trading_bot/.env) file to configure system defaults. You can also edit these values live via the dashboard.

```bash
# --- AI Provider ---
GEMINI_API_KEY=your_gemini_key_here    # Active dev key
CLAUDE_API_KEY=your_claude_key_here    # Client's paid key
AI_PROVIDER=gemini                     # Choose "gemini" or "claude"

# --- Alpaca Broker ---
ALPACA_API_KEY=your_alpaca_key_here
ALPACA_SECRET_KEY=your_alpaca_secret_here
ALPACA_BASE_URL=https://paper-api.alpaca.markets # Set to api.alpaca.markets for LIVE cash trading

# --- News Module ---
NEWS_MODULE_ENABLED=false
ALPHA_VANTAGE_KEY=your_alpha_vantage_key
```

---

## 3. How to Run the Bot

**Step 1: Start the server**
```bash
cd "d:\leif projects\n8n\trading_bot"
$env:PYTHONIOENCODING="utf-8"; python app.py
```

**Step 2: Access the Dashboard**
Open your browser and navigate to: **[http://localhost:5000/](http://localhost:5000/)**

**Step 3: Send Simulated Signals**
In a new terminal, run the simulator script to trigger events:
```bash
python test_signal.py
```
Select a scenario from the interactive menu (1-6 or A for all) to see live logs execute on the dashboard.

---

## 4. Key Security & Auto-Load Features

1. **Auto-Population**: The dashboard form automatically reads active keys from the `.env` file on load. 
2. **Masking Security**: Sensitive keys are masked (e.g. `AIzaSy...2mM`) on the screen so they are never exposed in plain text.
3. **Smart Saving**: Saving settings from the dashboard UI will not overwrite active keys with masked values.

---

## 5. Mode Switching & Handover Instructions

### Swapping Gemini ➡️ Claude (For handover to client)
1. Open the dashboard at [http://localhost:5000/](http://localhost:5000/).
2. Select **Claude** under the **AI Provider** dropdown.
3. Paste the client's paid **Claude API Key** in the input field.
4. Click **Save Settings**. (The bot will immediately direct future requests to Claude 3.5 Sonnet).

### Toggle-Off AI Judgment (Strict Mode)
If your client wants to disable the AI's discretion (preventing it from issuing `HOLD` decisions on strategy alerts):
* **Uncheck the "AI Co-Pilot" checkbox** on the dashboard.
* When unchecked, the AI acts as a **pure rules enforcer**: if price rules are met, it will instantly approve (`BUY`/`SELL`). If rules are violated, it will `REJECT`.

### Mock / Dry-Run Mode (No-Credentials Verification)
If Alpaca keys are empty or default placeholders, the bot automatically enables **Mock Mode**:
* It generates a realistic simulated price for the ticker.
* It asks the AI to analyze the trade based on the simulated price.
* If approved, it returns a simulated order ID (`[MOCK] Mock order ID ...`).
This allows you to verify the entire webhook flow without entering any broker details.

---

## 6. TradingView Webhook Connection Guide

To receive live alerts from the actual TradingView website:

### Alert Message JSON Template
When creating an alert on TradingView, set the **Webhook URL** to your server address (e.g., `http://your-server-ip:5000/webhook`) and paste this JSON in the **Message** text area:

```json
{
  "ticker": "{{ticker}}",
  "action": "BUY",
  "price": {{close}}
}
```
*(Use `"action": "SELL"` for sell alerts. TradingView will dynamically replace the symbol and closing price).*

---

## 7. Alpaca MFA Setup (Prerequisite for real execution)

Alpaca requires Multi-Factor Authentication (MFA) to access API keys. 
1. Log in to [https://app.alpaca.markets/](https://app.alpaca.markets/).
2. Under "Secure Your Account", click **Activate** next to Authenticator.
3. Configure your authenticator app. Once active, the paper trading keys module will appear on the right side of the Alpaca homepage.
4. Generate and copy your keys into the TradePilot dashboard.
