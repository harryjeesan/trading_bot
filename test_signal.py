"""
test_signal.py — TradingView Signal Simulator
Sends a fake trade signal to the bot, as if TradingView sent it.
Use this to test the full pipeline without needing a TradingView account.

Usage:
  python test_signal.py
"""

import requests

# ── Configuration ──────────────────────────────────────────
WEBHOOK_URL = "http://localhost:5000/webhook"

TEST_SIGNALS = [
    {
        "name": "Bargain BUY on Apple (AAPL) - below limits",
        "payload": {
            "ticker": "AAPL",
            "action": "BUY",
            "price":  135.00
        }
    },
    {
        "name": "High price SELL on Apple (AAPL) - above limits",
        "payload": {
            "ticker": "AAPL",
            "action": "SELL",
            "price":  175.00
        }
    },
    {
        "name": "Standard BUY on Microsoft (MSFT)",
        "payload": {
            "ticker": "MSFT",
            "action": "BUY",
            "price":  415.00
        }
    },
    {
        "name": "Standard SELL on Microsoft (MSFT)",
        "payload": {
            "ticker": "MSFT",
            "action": "SELL",
            "price":  430.00
        }
    },
    {
        "name": "Extremely high BUY on Nvidia (NVDA)",
        "payload": {
            "ticker": "NVDA",
            "action": "BUY",
            "price":  1200.00
        }
    },
    {
        "name": "Low panic SELL on Tesla (TSLA)",
        "payload": {
            "ticker": "TSLA",
            "action": "SELL",
            "price":  120.00
        }
    }
]


def run_tests():
    print("=" * 55)
    print("  TradePilot — Signal Simulator")
    print("=" * 55)
    print("  Available test signals:")
    for i, test in enumerate(TEST_SIGNALS, 1):
        payload = test["payload"]
        print(f"  [{i}] {test['name']} ({payload['action']} {payload['ticker']} @ ${payload['price']})")
    print("  [A] Run ALL test signals")
    print("=" * 55)

    try:
        choice = input("Select an option (1-6 or A): ").strip().upper()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")
        return
    
    selected_tests = []
    if choice == 'A' or choice == '':
        selected_tests = TEST_SIGNALS
        print("\nRunning ALL tests...")
    elif choice.isdigit() and 1 <= int(choice) <= len(TEST_SIGNALS):
        selected_tests = [TEST_SIGNALS[int(choice) - 1]]
    else:
        print("Invalid selection. Exiting.")
        return

    print(f"\nSending signals to: {WEBHOOK_URL}\n")

    for i, test in enumerate(selected_tests, 1):
        print(f"[Test {i}] {test['name']}")
        print(f"         Payload: {test['payload']}")

        try:
            res = requests.post(WEBHOOK_URL, json=test["payload"], timeout=10)
            print(f"         Response: {res.status_code} — {res.json()}\n")
        except requests.ConnectionError:
            print("         ❌ ERROR: Could not connect to bot server.")
            print("         Make sure 'python app.py' is running first!\n")
            break
        except Exception as e:
            print(f"         ❌ ERROR: {e}\n")

    print("=" * 55)
    print("  Check the dashboard for live AI decisions!")
    print("  http://localhost:5000")
    print("=" * 55)


if __name__ == "__main__":
    run_tests()
