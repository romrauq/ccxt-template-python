# get_balance.py

import os
import ccxt
from dotenv import load_dotenv


def get_binance_balance():
    load_dotenv()  # Load .env variables

    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        raise ValueError("Missing Binance API credentials in environment variables.")

    binance = ccxt.binance(
        {"apiKey": api_key, "secret": api_secret, "enableRateLimit": True}
    )

    try:
        balance = binance.fetch_balance()
        return balance["total"]
    except ccxt.BaseError as e:
        print(f"Error fetching balance: {e}")
        return None
