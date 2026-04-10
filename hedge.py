"""
Delta hedging exercise.

This module calculates net delta exposure per ticker and recommends
hedge quantities to achieve delta neutrality.
"""

from __future__ import annotations

from risk.trades import Trade, BuySell
from risk.market_data import get_spot
from risk.option_pricing import option_pricer
from risk.valuation import VALUATION_DATE


def run(trades: list[Trade]) -> None:
    """
    Calculate the net delta and create a delta-flat hedge for the book.

    For each trade:
    - Equities: delta = signed_quantity (delta = 1)
    - Options: delta = Black-Scholes delta × 100 × signed_quantity
    - signed_quantity = quantity if BUY else -quantity

    Aggregates net delta by ticker and recommends opposite quantity to hedge.

    Args:
        trades: List of Trade objects from the sample data.
    """
    ticker_deltas = {}
    spot_data = get_spot()

    for trade in trades:
        signed_qty = trade.quantity if trade.buy_sell == BuySell.BUY else -trade.quantity
        if trade.is_option:
            # Options: apply Black-Scholes delta with signed quantity
            spot = spot_data.get_spot(trade.ticker)
            if spot <= 0.0:
                delta = 0.0
            else:
                time_to_expiry_years = (trade.expiry - VALUATION_DATE).days / 365.25
                delta = option_pricer(spot, trade.strike, time_to_expiry_years, trade.option_type).delta * 100 * signed_qty
        else:
            # Equities: delta = 1 per share, signed by buy/sell
            delta = signed_qty
        
        ticker_deltas[trade.ticker] = ticker_deltas.get(trade.ticker, 0.0) + delta

    print("--- Delta Exposure per Ticker ---")
    for ticker, net_delta in ticker_deltas.items():
        hedge_required = -net_delta
        print(f"{ticker}: Net Delta {net_delta:.2f} | Recommended Hedge: {hedge_required:.2f} shares")
    """ raise NotImplementedError """
