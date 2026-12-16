"""Entry point.

    python main.py run                 one live day: update, re-select if due, trade, log, report
    python main.py backtest --years 3  walk forward test on real history (fresh database)
    python main.py demo                same walk forward test on a simulated market (no internet)
"""
from __future__ import annotations

import argparse
import os

import config as C
from database import DB
from portfolio_manager import Engine
from reporter import write_report

LOOKBACK = C.FORMATION_DAYS + C.Z_WINDOW + 40


def walk_forward(feed_prices, db_url: str, start_idx: int) -> DB:
    """Replay history one day at a time. On day t the engine sees prices[: t + 1] only."""
    if db_url.startswith("sqlite:///") and os.path.exists(db_url[10:]):
        os.remove(db_url[10:])
    db = DB(db_url)
    eng = Engine(db, C)
    for t in range(start_idx, len(feed_prices)):
        eng.process_day(feed_prices.iloc[max(0, t + 1 - LOOKBACK): t + 1])
    return db


def main() -> None:
    ap = argparse.ArgumentParser(description="Cross-asset statistical arbitrage engine")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("run")
    b = sub.add_parser("backtest")
    b.add_argument("--years", type=float, default=3)
    d = sub.add_parser("demo")
    d.add_argument("--days", type=int, default=900)
    args = ap.parse_args()

    if args.cmd == "run":
        from data_feed import YahooFeed
        prices = YahooFeed().closes(C.UNIVERSE, LOOKBACK)
        db = DB(C.DATABASE_URL)
        row = Engine(db, C).process_day(prices)
        print(row)
        print(write_report(db, C.CAPITAL, C.REPORT_DIR, "latest", "Live paper portfolio",
                           "Live paper trading on daily closes. Started December 2026."))

    elif args.cmd == "backtest":
        from data_feed import YahooFeed
        n = int(args.years * 252) + C.FORMATION_DAYS
        prices = YahooFeed().closes(C.UNIVERSE, n)
        db = walk_forward(prices, "sqlite:///ledger/backtest.db", C.FORMATION_DAYS)
        print(write_report(db, C.CAPITAL, C.REPORT_DIR, "backtest", f"Walk forward backtest, {args.years:g} years",
                           "Spreads are re-selected every month using only the trailing year of data, so every "
                           "trade is out of sample. Costs of 2 bps per leg are included."))

    else:
        from data_feed import SimulatedFeed
        groups = {"simA": ["SIM_A1", "SIM_A2", "SIM_A3"], "simB": ["SIM_B1", "SIM_B2"],
                  "simC": ["SIM_C1", "SIM_C2", "SIM_C3"]}
        feed = SimulatedFeed(groups, n_days=args.days, loners=("SIM_X1", "SIM_X2"))
        groups["noise"] = ["SIM_X1", "SIM_X2"]      # loners get tested too; they should fail
        C.GROUPS = groups
        db = walk_forward(feed.prices, "sqlite:///demo_output/demo.db", C.FORMATION_DAYS)
        print(write_report(db, C.CAPITAL, "demo_output", "demo", "Demo on a simulated market",
                           "Fake prices built to contain mean reverting spreads. Shows the plumbing, "
                           "not evidence of an edge."))


if __name__ == "__main__":
    main()
