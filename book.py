"""
Book valuation exercise.

This module calculates the mark-to-market (MtM) value of a trading book,
aggregating values by ticker and determining position direction.
"""

from __future__ import annotations

from risk.trades import BuySell, Trade
from risk.market_data import get_spot


def run(trades: list[Trade]) -> None:
    """
    Calculate the total mark-to-market of each ticker and book and print the results.

    For each trade:
    - Equities: MtM = signed_quantity × spot_price
    - Options: MtM = signed_quantity × 100 × spot_price
    - signed_quantity = quantity if BUY else -quantity

    Aggregates by ticker, determines direction (LONG/SHORT/FLAT), and prints summary.

    Args:
        trades: List of Trade objects from the sample data.
    """
    ticker_mtms = {}
    total_book_mtm = 0.0
    spot_data = get_spot()

    for trade in trades:
        direction = 1 if trade.buy_sell == BuySell.BUY else -1
        spot = spot_data.get_spot(trade.ticker)
        multiplier = 100 if trade.is_option else 1
        mtm = direction * trade.quantity * multiplier * spot

        ticker_mtms[trade.ticker] = ticker_mtms.get(trade.ticker, 0.0) + mtm
        total_book_mtm += mtm

    print("--- Portfolio Mark-to-Market ---")
    for ticker, mtm in ticker_mtms.items():
        position = "LONG" if mtm > 0 else "SHORT" if mtm < 0 else "FLAT"
        print(f"{ticker:5}: ${mtm:12,.2f} | Direction: {position}")

    print("-" * 40)
    print(f"TOTAL BOOK MTM: ${total_book_mtm:,.2f}")