from datetime import datetime
import os
import ccxt
from scripts.get_balance import get_binance_balance
import logging

# ---------------- Logger Setup ----------------
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

wallet_logger = logging.getLogger("WALLET_BALANCE")
wallet_logger.setLevel(logging.INFO)

if not wallet_logger.handlers:
    file_handler = logging.FileHandler(os.path.join(LOG_DIR, "wallet_balance.log"))
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%d-%m-%Y %h:%m:%S",
    )
    file_handler.setFormatter(formatter)
    wallet_logger.addHandler(file_handler)


# ---------------- Functions ----------------
def get_asset_price_in_usdt(asset_symbol, exchange):
    if asset_symbol == "USDT":
        return 1.0
    try:
        symbol = f"{asset_symbol}/USDT"
        ticker = exchange.fetch_ticker(symbol)
        return ticker["last"]
    except Exception:
        return None


def format_number(value, decimals=6):
    """Formats numbers with trimmed trailing zeros and limited decimal places."""
    if isinstance(value, float):
        return f"{value:.{decimals}f}".rstrip("0").rstrip(".") or "0"
    return str(value)


def log_and_print(message, level="info"):
    """Logs and prints a message with the same content."""
    print(message)
    getattr(wallet_logger, level)(message)


# ---------------- Main ----------------
def main():
    balance = get_binance_balance()

    if balance:
        current_time = datetime.now()
        log_and_print(current_time.strftime("[%I:%M:%S %d/%m/%Y]"))
        log_and_print("Spot Wallet Balances:")
        log_and_print("-" * 64)

        binance = ccxt.binance()
        asset_data = []
        total_usd_value = 0.0

        for asset, amount in balance.items():
            if amount > 0:
                price = get_asset_price_in_usdt(asset, binance)
                value_usd = amount * price if price else 0
                total_usd_value += value_usd

                asset_data.append(
                    {
                        "asset": asset,
                        "amount": amount,
                        "price": price,
                        "value_usd": value_usd,
                    }
                )

        # Sort by highest USD value
        sorted_assets = sorted(asset_data, key=lambda x: x["value_usd"], reverse=True)

        # Table header
        log_and_print(
            f"{'Asset':<8}{'Amount':<18}{'Price(USDT)':<15}{'Value(USDT)':<15}{'(%)':<6}"
        )
        log_and_print("-" * 64)

        for item in sorted_assets:
            asset = item["asset"]
            amount = item["amount"]
            price = item["price"]
            value_usd = item["value_usd"]

            percentage = (value_usd / total_usd_value * 100) if total_usd_value else 0

            formatted_amount = format_number(amount, decimals=8)
            formatted_price = (
                f"${price:,.2f}"
                if price and price > 0.01
                else f"${price:.8f}"
                if price
                else "unavailable"
            )
            formatted_value = f"${value_usd:,.2f}" if value_usd else "unavailable"
            formatted_percentage = f"{percentage:.2f}%"

            log_and_print(
                f"{asset:<8}{formatted_amount:<18}{formatted_price:<15}{formatted_value:<15}{formatted_percentage:<6}"
            )

        # BTC conversion
        btc_price = get_asset_price_in_usdt("BTC", binance)
        total_btc_value = total_usd_value / btc_price if btc_price else 0

        formatted_total_usd = format_number(total_usd_value, decimals=2)
        formatted_total_btc = format_number(total_btc_value, decimals=8)

        log_and_print("-" * 64)
        log_and_print(f"{'Total USD Value:':<30}{'$' + formatted_total_usd}")
        log_and_print(f"{'Total BTC Value:':<30}{formatted_total_btc} BTC\n")
        log_and_print("-" * 64)

    else:
        log_and_print("Could not retrieve balance.", level="error")


if __name__ == "__main__":
    main()
