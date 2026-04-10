from __future__ import annotations

import argparse
from pathlib import Path

import book as exercise_book
import country_spot_shock as exercise_country_spot_shock
import hedge as exercise_hedge
import realized_vol as exercise_realized_vol
import spot_shock as exercise_spot_shock
from risk.trades import load_trades


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="dummy_risk_app",
        description="Dummy risk exercise runner.",
    )
    p.add_argument(
        "test",
        choices=(
            "book",
            "hedge",
            "spot-shock",
            "country-spot-shock",
            "realized-vol",
        ),
        metavar="TEST",
        help="Which exercise to run.",
    )
    p.add_argument(
        "--spot-stress",
        type=float,
        default=-5.0,
        dest="spot_stress",
        help="Spot stress (%% points) for spot-shock; ignored otherwise.",
    )
    return p


def _default_trades_path() -> Path:
    return Path(__file__).resolve().parent / "data" / "sample_trades.csv"


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    trades = load_trades(_default_trades_path())

    if args.test == "book":
        exercise_book.run(trades)
    elif args.test == "hedge":
        exercise_hedge.run(trades)
    elif args.test == "spot-shock":
        exercise_spot_shock.run(trades, spot_stress=args.spot_stress)
    elif args.test == "country-spot-shock":
        exercise_country_spot_shock.run(trades)
    elif args.test == "realized-vol":
        exercise_realized_vol.run(trades)


if __name__ == "__main__":
    main()
