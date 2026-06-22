> [!NOTE]
> This project was developed as part of an Upwork contract.
# TradePilot — AI Stock Trading Bot

An automated stock trading bot that receives buy/sell alerts from TradingView via webhooks, passes them through customizable pricing rules and optional AI judgment (Gemini/Claude), and executes the orders on Alpaca. It includes a premium real-time dashboard UI for configuration and log monitoring.

## Features

- **Automated Webhook Receiver:** Accepts TradingView alerts, parses them, and initiates trading workflows.
- **AI-Powered Analysis:** Integrates Gemini and Claude APIs to analyze market sentiment or validate trade signals before placing orders.
- **Alpaca Broker Integration:** Executes trades directly via Alpaca's API (supports Paper Trading, Live Cash Trading, and a Mock Mode for testing).
- **Glassmorphic Dashboard:** Built with custom vanilla CSS and JS, offering a premium dark-mode dashboard for adjusting configurations, testing alerts, and observing live-streamed SSE logs.
- **Interactive Simulator (`test_signal.py`):** Command-line testing utility to mock and fire TradingView webhook payloads for validation.

## Tech Stack

- **Backend:** Python, Flask, Server-Sent Events (SSE)
- **AI Integrations:** Google Gemini, Anthropic Claude
- **Broker Interface:** Alpaca API
- **Frontend:** Vanilla HTML5, CSS3 (Glassmorphism), JavaScript (Fetch & SSE)

## Getting Started

### 1. Prerequisites
Ensure Python 3.9+ is installed.

### 2. Installation
Navigate to the directory and install dependencies:
```bash
cd trading_bot
pip install -r requirements.txt
```

### 3. Environment Configuration
Create a `.env` file (you can copy `.env.example` as a template):
```bash
# AI Keys
GEMINI_API_KEY=your_key
CLAUDE_API_KEY=your_key
AI_PROVIDER=gemini # "gemini" or "claude"

# Alpaca Keys
ALPACA_API_KEY=your_alpaca_key
ALPACA_SECRET_KEY=your_alpaca_secret
ALPACA_BASE_URL=https://paper-api.alpaca.markets
```

### 4. Running the Server
Start the Flask web app:
```bash
python app.py
```
Open your browser and navigate to `http://localhost:5000` to view the dashboard.

### 5. Running the Simulator
In a separate terminal, test the system using the interactive CLI simulator:
```bash
python test_signal.py
```

