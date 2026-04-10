from __future__ import annotations

import csv
from abc import ABC
from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from pathlib import Path

from risk.option_pricing import OptionType


class BuySell(StrEnum):
    BUY = "BUY"
    SELL = "SELL"


@dataclass(frozen=True)
class Trade(ABC):
    trade_id: int
    ticker: str
    country: str
    buy_sell: BuySell
    quantity: int

    @property
    def is_option(self) -> bool:
        return isinstance(self, EquityOptionTrade)


@dataclass(frozen=True)
class EquityTrade(Trade):
    pass


@dataclass(frozen=True)
class EquityOptionTrade(Trade):
    expiry: date
    strike: float
    option_type: OptionType


def load_trades(path: Path) -> list[Trade]:
    rows: list[Trade] = []
    with path.open(encoding="utf-8") as f:
        for csv_trade in csv.DictReader(f):
            trade_id = int(csv_trade["trade_id"])
            ticker = csv_trade["ticker"]
            country = csv_trade["country"].strip().upper()
            buy_sell = BuySell(csv_trade["side"])
            quantity = int(csv_trade["quantity"])
            if csv_trade["asset_type"] == "OPTION":
                rows.append(
                    EquityOptionTrade(
                        trade_id=trade_id,
                        ticker=ticker,
                        country=country,
                        buy_sell=buy_sell,
                        quantity=quantity,
                        expiry=date.fromisoformat(csv_trade["expiry"]),
                        strike=float(csv_trade["strike"]),
                        option_type=OptionType(csv_trade["option_type"]),
                    )
                )
            else:
                rows.append(
                    EquityTrade(
                        trade_id=trade_id,
                        ticker=ticker,
                        country=country,
                        buy_sell=buy_sell,
                        quantity=quantity,
                    )
                )
    return rows
