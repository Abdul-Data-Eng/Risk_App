"""
Country spot shock exercise.

This module evaluates worst-case losses for each country under predefined
stress scenarios.
"""

from __future__ import annotations

from typing import NamedTuple

from risk.trades import BuySell, Trade
from risk.market_data import get_spot


class CountrySpotShockPct(NamedTuple):
    up_pct: int
    down_pct: int


COUNTRY_SPOT_SHOCKS_PCT: dict[str, CountrySpotShockPct] = {
    "GB": CountrySpotShockPct(5, 10),
    "DE": CountrySpotShockPct(5, 10),
    "FR": CountrySpotShockPct(15, 10),
    "JP": CountrySpotShockPct(10, 15),
}

DEFAULT_COUNTRY_SPOT_SHOCK_PCT = CountrySpotShockPct(1, 1)


def run(trades: list[Trade]) -> None:
    """
    Calculate the worst performing country based on stress definitions.

    For each trade, computes current value with signed quantity, applies
    up and down stress scenarios, takes the worst case (min of stressed values),
    and aggregates by country.

    Stress scenarios:
    - GB/DE: +5% up, -10% down
    - FR: +15% up, -10% down
    - JP: +10% up, -15% down
    - Others: +1% up, -1% down

    Args:
        trades: List of Trade objects from the sample data.
    """
    country_losses = {}
    spot_data = get_spot()

    for trade in trades:
        shock = COUNTRY_SPOT_SHOCKS_PCT.get(trade.country, DEFAULT_COUNTRY_SPOT_SHOCK_PCT)
        multiplier = 100 if trade.is_option else 1
        signed_qty = trade.quantity if trade.buy_sell == BuySell.BUY else -trade.quantity
        current_val = signed_qty * multiplier * spot_data.get_spot(trade.ticker)
        
        # Test both up and down shocks to find the worst performance
        loss_up = current_val * (shock.up_pct / 100.0)
        loss_down = current_val * (-shock.down_pct / 100.0)
        
        # We track the minimum (most negative) result
        worst_case = min(loss_up, loss_down, 0.0)
        country_losses[trade.country] = country_losses.get(trade.country, 0.0) + worst_case

    for country, loss in country_losses.items():
        print(f"Country: {country} | Total Scenario Loss: {loss:,.2f}")
