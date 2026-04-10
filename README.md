# dummy_risk_app

Skeleton for a small equities-and-options book and risk exercise. Implement the exercise modules at the repo root; how you get there (outputs, conventions, edge cases) is for you to decide.

## Setup

- Python 3.11+ (see `pyproject.toml`).
- Virtual environment (from the repo root):

  ```bash
  python3.11 -m venv .venv
  source .venv/bin/activate   # Windows: .venv\Scripts\activate
  pip install -e .
  ```

## Assumptions

- All trades and market data are in the same currency (no FX).
- Listed equity options use a contract size of 100 shares of underlying per contract (apply `quantity` accordingly).
- Equities are delta 1.

## Exercises

| Test         | Module        | Expected outcome |
|-------------|---------------|------------------|
| book        | `book.py`     | Print total book mark-to-market; print each ticker’s market value and direction (e.g. long or short). |
| hedge       | `hedge.py`    | Net exposure to the underlying, per ticker, plus a concise delta-hedge recommendation for the book. |
| spot-shock  | `spot_shock.py` | Apply `spot_stress` only to net-long tickers; print the ticker and value of the worst loss. |
| country-spot-shock | `country_spot_shock.py` | Worst loss for each country under pre-defined stress scenarios. |
| realized-vol | `realized_vol.py` | From historical spots in `risk.returns_data`, define realized vol and use it in pricing; show your result (e.g. print). |

Implement the bodies of `run`; raising `NotImplementedError` is only the starting point.

## CLI

```text
python main.py {book|hedge|spot-shock|country-spot-shock|realized-vol} [options]
```

## What’s in `risk` (use as-is)

Helpers (see the modules for details):

- `load_trades` — `risk.trades`
- `get_spot` — `risk.market_data` (`SpotMarketData`)
- `option_pricer` — `risk.option_pricing`
- `risk.returns_data` — `SpotHistoryMap` (raw historical spots in `ticker_spot_history.csv`).
