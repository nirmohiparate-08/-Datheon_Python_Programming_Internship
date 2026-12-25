"""Stock Portfolio Performance Tracker. Run: python portfolio.py"""

import csv
import math
from datetime import datetime
from pathlib import Path

try:
    import yfinance  # optional: pip install yfinance
except ImportError:
    yfinance = None

BASE = Path(__file__).parent
TICKER_FILE = BASE / "sp500.csv"
SUMMARY_FILE = BASE / "portfolio_summary.csv"
FIELDS = [
    "timestamp", "ticker", "company", "quantity", "buy_price", "current_price",
    "price_source", "invested", "current_value", "gain_loss", "gain_loss_pct",
]


def load_tickers(path):
    """Return {symbol: company name} from the S&P 500 CSV."""
    try:
        with open(path, newline="", encoding="utf-8-sig") as file:
            return {row["Symbol"].strip().upper(): row["Security"].strip()
                    for row in csv.DictReader(file)}
    except (OSError, KeyError):
        print(f"Warning: could not load '{path.name}', tickers won't be checked.")
        return {}


def ask_positive(prompt):
    """Ask until the user enters a number greater than zero."""
    while True:
        try:
            value = float(input(prompt).strip().replace(",", ""))
        except ValueError:
            value = 0
        if value > 0 and math.isfinite(value):
            return value
        print("  Please enter a number greater than 0.")


def live_price(ticker):
    """Return the latest price from Yahoo Finance, or None if unavailable."""
    if yfinance is None:
        return None
    try:
        # Yahoo writes BRK.B as BRK-B
        history = yfinance.Ticker(ticker.replace(".", "-")).history(period="5d")
        price = float(history["Close"].dropna().iloc[-1])
    except Exception:  # network, rate limit or unknown symbol
        return None
    return price if price > 0 else None


def get_positions(tickers):
    """Collect holdings into {ticker: {"quantity": q, "buy_price": p}}."""
    positions = {}
    while True:
        ticker = input("\nTicker symbol (press Enter to finish): ").strip().upper()
        if not ticker:
            return positions
        if tickers and ticker not in tickers:
            print(f"  '{ticker}' is not in the S&P 500 list. Try again.")
            continue
        print(f"  {tickers.get(ticker, ticker)}")

        quantity = ask_positive("  Number of shares: ")
        buy_price = ask_positive("  Buy price per share ($): ")

        # Buying the same stock again: combine and average the buy price
        if ticker in positions:
            old = positions[ticker]
            total = old["quantity"] + quantity
            buy_price = (old["quantity"] * old["buy_price"]
                         + quantity * buy_price) / total
            quantity = total
            print(f"  Combined: {quantity:g} shares at average ${buy_price:,.2f}")

        positions[ticker] = {"quantity": quantity, "buy_price": buy_price}


def build_report(positions, tickers):
    """Price each holding and calculate its performance."""
    rows = []
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("\nFetching current prices...")
    for ticker, position in positions.items():
        price, source = live_price(ticker), "live"
        if price is None:
            price = ask_positive(f"  No live price for {ticker}. Current price ($): ")
            source = "manual"

        invested = position["quantity"] * position["buy_price"]
        value = position["quantity"] * price
        rows.append({
            "timestamp": stamp,
            "ticker": ticker,
            "company": tickers.get(ticker, ""),
            "quantity": position["quantity"],
            "buy_price": round(position["buy_price"], 2),
            "current_price": round(price, 2),
            "price_source": source,
            "invested": round(invested, 2),
            "current_value": round(value, 2),
            "gain_loss": round(value - invested, 2),
            "gain_loss_pct": round((value - invested) / invested * 100, 2),
        })
    return rows


def totals(rows):
    invested = sum(row["invested"] for row in rows)
    value = sum(row["current_value"] for row in rows)
    gain = value - invested
    return invested, value, gain, gain / invested * 100 if invested else 0


def show_report(rows):
    line = "-" * 78
    print(f"\n{line}")
    print(f"{'Ticker':<8}{'Qty':>9}{'Buy $':>11}{'Now $':>11}"
          f"{'Value $':>14}{'Gain/Loss $':>15}{'%':>10}")
    print(line)
    for r in rows:
        print(f"{r['ticker']:<8}{r['quantity']:>9g}{r['buy_price']:>11,.2f}"
              f"{r['current_price']:>11,.2f}{r['current_value']:>14,.2f}"
              f"{r['gain_loss']:>+15,.2f}{r['gain_loss_pct']:>+9.2f}%")
    invested, value, gain, percent = totals(rows)
    print(line)
    print(f"Total invested:  ${invested:,.2f}")
    print(f"Current value:   ${value:,.2f}")
    print(f"Total gain/loss: {gain:+,.2f} USD ({percent:+.2f}%)")


def save_report(rows, path):
    """Append to the CSV so earlier runs are kept as a performance log."""
    new_file = not path.exists() or path.stat().st_size == 0
    invested, value, gain, percent = totals(rows)
    total_row = {
        "timestamp": rows[0]["timestamp"], "ticker": "TOTAL",
        "invested": round(invested, 2), "current_value": round(value, 2),
        "gain_loss": round(gain, 2), "gain_loss_pct": round(percent, 2),
    }
    try:
        with open(path, "a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            if new_file:
                writer.writeheader()
            writer.writerows(rows + [total_row])
    except OSError as error:
        print(f"\nCould not save (is the file open in Excel?): {error}")
    else:
        print(f"\nSaved to {path.name}")


def main():
    print("=== STOCK PORTFOLIO TRACKER ===")
    tickers = load_tickers(TICKER_FILE)
    try:
        positions = get_positions(tickers)
        if not positions:
            print("No holdings entered.")
            return
        rows = build_report(positions, tickers)
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")
        return
    show_report(rows)
    save_report(rows, SUMMARY_FILE)


if __name__ == "__main__":
    main()
