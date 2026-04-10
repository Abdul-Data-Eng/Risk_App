"""
Realized volatility exercise.

This module calculates historical volatility from spot price data and uses
it for option pricing.
"""

from __future__ import annotations
import numpy as np
from risk.returns_data import SpotHistoryMap
from risk.trades import Trade
from risk.option_pricing import option_pricer
from risk.valuation import VALUATION_DATE

_TRADING_DAYS_PER_YEAR = 252


def run(trades: list[Trade]) -> None:
    """
    Calculate realized volatility from historical spots and price options.

    For each option trade:
    - Load historical prices for the ticker
    - Compute log returns: diff(log(prices)) * 100 (for %)
    - Realized vol = std(log_returns) * sqrt(252)
    - If insufficient history (<3 prices), use 20% default
    - Price option using Black-Scholes with calculated vol

    Beyond this are factors like mean reversion, GARCH for volatility clustering,
    and dividend yields for more accurate modeling.

    Args:
        trades: List of Trade objects from the sample data.
    """
    history = SpotHistoryMap.load()
    
    for trade in trades:
        if not trade.is_option:
            continue
            
        prices = history.get_history(trade.ticker)
        if len(prices) > 2:
            # Calculate log returns and annualized volatility
            log_returns = np.diff(np.log(prices))
            realized_vol = np.std(log_returns) * np.sqrt(_TRADING_DAYS_PER_YEAR)
        else:
            realized_vol = 0.20  # Default 20%
            
        # Price using the calculated volatility
        spot = prices[-1] if prices else 0.0
        if spot <= 0.0:
            price = 0.0
        else:
            time_to_expiry_years = (trade.expiry - VALUATION_DATE).days / 365.25
            price = option_pricer(spot, trade.strike, time_to_expiry_years, trade.option_type, volatility=realized_vol).pv
        print(f"Ticker: {trade.ticker} | Realized Vol: {realized_vol:.2%} | Option Price: {price:.2f}")

    # Addressing the question in the docstring:
    # Other factors: Mean reversion, volatility clustering (GARCH), and 
    # dividend yields are critical when moving beyond simple realized vol.
