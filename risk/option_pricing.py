from __future__ import annotations

import math
from enum import StrEnum
from typing import NamedTuple

from scipy.stats import norm


class OptionType(StrEnum):
    CALL = "CALL"
    PUT = "PUT"


class OptionPrice(NamedTuple):
    """European option mark (`pv`) and delta, both **per one share** of
    underlying."""

    pv: float
    delta: float


def option_pricer(
    spot: float,
    strike: float,
    time_to_expiry_years: float,
    option_type: OptionType = OptionType.CALL,
    *,
    volatility: float = 0.2,
    risk_free_rate: float = 0.05,
) -> OptionPrice:
    """Black–Scholes European pricer; returns PV and delta per share (see
    ``OptionPrice``)."""
    if time_to_expiry_years <= 0.0:
        if option_type == OptionType.CALL:
            pv = max(spot - strike, 0.0)
            delta = 1.0 if spot > strike else (0.5 if spot == strike else 0.0)
        else:
            pv = max(strike - spot, 0.0)
            delta = -1.0 if spot < strike else (-0.5 if spot == strike else 0.0)
        return OptionPrice(pv=float(pv), delta=float(delta))

    if volatility < 0.0:
        raise ValueError("volatility must be non-negative")

    if volatility == 0.0:
        discount_risk_free = math.exp(-risk_free_rate * time_to_expiry_years)
        forward = spot * math.exp(risk_free_rate * time_to_expiry_years)
        if option_type == OptionType.CALL:
            pv = max(spot - discount_risk_free * strike, 0.0)
            if forward > strike:
                delta = 1.0
            elif forward == strike:
                delta = 0.5
            else:
                delta = 0.0
        else:
            pv = max(discount_risk_free * strike - spot, 0.0)
            if forward < strike:
                delta = -1.0
            elif forward == strike:
                delta = -0.5
            else:
                delta = 0.0
        return OptionPrice(pv=float(pv), delta=float(delta))

    sqrt_time = math.sqrt(time_to_expiry_years)
    carry = risk_free_rate + 0.5 * volatility * volatility
    d1 = (math.log(spot / strike) + carry * time_to_expiry_years) / (
        volatility * sqrt_time
    )
    d2 = d1 - volatility * sqrt_time
    discount_risk_free = math.exp(-risk_free_rate * time_to_expiry_years)

    if option_type == OptionType.CALL:
        pv = spot * norm.cdf(d1) - discount_risk_free * strike * norm.cdf(d2)
        delta = norm.cdf(d1)
    else:
        pv = discount_risk_free * strike * norm.cdf(-d2) - spot * norm.cdf(-d1)
        delta = norm.cdf(d1) - 1.0

    return OptionPrice(pv=float(pv), delta=float(delta))
