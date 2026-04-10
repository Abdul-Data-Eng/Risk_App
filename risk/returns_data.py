from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen=True)
class SpotHistoryMap:
    """Ticker -> (calendar date -> spot)."""

    by_ticker: dict[str, dict[date, float]]

    @classmethod
    def load(cls) -> SpotHistoryMap:
        return cls.from_csv()

    @classmethod
    def from_csv(cls) -> SpotHistoryMap:
        root = Path(__file__).resolve().parent
        path = root.parent / "data" / "ticker_spot_history.csv"
        built: dict[str, dict[date, float]] = {}
        with path.open(encoding="utf-8") as f:
            for row in csv.DictReader(f):
                t = row["ticker"].strip().upper()
                d = date.fromisoformat(row["date"])
                s = float(row["spot"])
                built.setdefault(t, {})[d] = s
        return cls(by_ticker=built)

    def get_history(self, ticker: str) -> list[float]:
        if ticker not in self.by_ticker:
            return []
        return [p for d, p in sorted(self.by_ticker[ticker].items())]
