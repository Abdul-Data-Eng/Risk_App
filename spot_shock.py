"""
Spot shock exercise.

This module applies a spot price stress to net-long positions and identifies
the ticker with the worst loss.
"""

from __future__ import annotations

from risk.trades import BuySell, Trade
from risk.market_data import get_spot


def run(trades: list[Trade], *, spot_stress: float) -> None:
    """
    Stress each ticker by the given spot stress and print the largest loosing ticker.

    Calculates net quantity per ticker (signed), applies stress only to net-long
    positions (net_qty > 0), computes loss = net_qty × spot × (stress / 100),
    and finds the ticker with the most negative loss.

    Args:
        trades: List of Trade objects from the sample data.
        spot_stress: Stress percentage (e.g., -5.0 for -5%).
    """
    ticker_exposure = {}
    spot_data = get_spot()

    for trade in trades:
        multiplier = 100 if trade.is_option else 1
        signed_qty = trade.quantity if trade.buy_sell == BuySell.BUY else -trade.quantity
        ticker_exposure[trade.ticker] = ticker_exposure.get(trade.ticker, 0.0) + (signed_qty * multiplier)

    worst_ticker = None
    worst_loss = 0.0

    for ticker, net_qty in ticker_exposure.items():
        # Apply stress only to net-long tickers as per README
        if net_qty > 0:
            current_price = spot_data.get_spot(ticker)
            # spot_stress is in percentage points (e.g., -5.0)
            loss = net_qty * current_price * (spot_stress / 100.0)
            
            if loss < worst_loss:
                worst_loss = loss
                worst_ticker = ticker

    if worst_ticker:
        print(f"Worst Loss: {worst_ticker} with a loss of {worst_loss:,.2f}")
    else:
        print("No net-long positions to stress.")
