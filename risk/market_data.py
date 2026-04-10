from __future__ import annotations

import csv
from pathlib import Path


class SpotMarketData:
    def __init__(self) -> None:
        _pkg_root = Path(__file__).resolve().parent
        self._path = _pkg_root.parent / "data" / "spots.csv"
        self._spots: dict[str, float] = {}
        with self._path.open(encoding="utf-8") as f:
            for row in csv.DictReader(f):
                self._spots[row["underlying"].strip().upper()] = float(row["spot"])

    def get_spot(self, ticker: str) -> float:
        return self._spots.get(ticker.upper(), 0.0)


def get_spot() -> SpotMarketData:
    return SpotMarketData()
