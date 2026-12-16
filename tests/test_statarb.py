"""Run with:  python -m pytest -q
Set TEST_DATABASE_URL to a PostgreSQL URL to also run the engine against Postgres."""
import math
import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config as C  # noqa: E402
from cointegration import half_life, select_spreads, engle_granger_pair  # noqa: E402
from data_feed import SimulatedFeed  # noqa: E402
from database import DB, daily_pnl, trades  # noqa: E402
from portfolio_manager import Engine  # noqa: E402
from signal_generator import entry_signal, exit_reason  # noqa: E402


def _ar1(b, n=4000, seed=0):
    rng = np.random.default_rng(seed)
    x = np.zeros(n)
    for t in range(1, n):
        x[t] = (1 + b) * x[t - 1] + rng.normal()
    return pd.Series(x)


def test_half_life_matches_theory():
    b = -0.1                                   # gap shrinks 10% a day
    expected = math.log(0.5) / math.log(0.9)   # about 6.6 days
    assert abs(half_life(_ar1(b)) - expected) < 0.8


def test_cointegrated_pair_found_and_random_walks_rejected():
    feed = SimulatedFeed({"g": ["A", "B"]}, n_days=300, seed=4, loners=("X", "Y"))
    log_p = np.log(feed.prices)
    good = engle_granger_pair(log_p, "A", "B")
    bad = engle_granger_pair(log_p, "X", "Y")
    assert good is not None and good.pvalue < 0.05
    assert bad is None or bad.pvalue > 0.05


def test_selection_only_picks_real_relationships():
    groups = {"g1": ["A1", "A2", "A3"], "noise": ["X1", "X2", "X3"]}
    feed = SimulatedFeed({"g1": ["A1", "A2", "A3"]}, n_days=300, seed=5, loners=("X1", "X2", "X3"))
    chosen = select_spreads(feed.prices.tail(252), groups, C)
    assert chosen, "expected at least one spread"
    assert all(sp.group == "g1" for sp in chosen)


def test_signal_rules():
    assert entry_signal(-2.3, 2.0, 4.0) == 1
    assert entry_signal(2.3, 2.0, 4.0) == -1
    assert entry_signal(1.0, 2.0, 4.0) == 0
    assert entry_signal(-4.5, 2.0, 4.0) == 0          # already past the stop: don't catch a falling knife
    assert exit_reason(1, -0.3, 2, 5, 0.5, 4.0, 3) == "reverted"
    assert exit_reason(-1, 4.2, 2, 5, 0.5, 4.0, 3) == "stop_loss"
    assert exit_reason(1, -1.5, 16, 5, 0.5, 4.0, 3) == "time_stop"
    assert exit_reason(1, -1.5, 2, 5, 0.5, 4.0, 3) is None


def _run_engine(url):
    groups = {"g1": ["A1", "A2"], "g2": ["B1", "B2", "B3"]}
    feed = SimulatedFeed(groups, n_days=420, seed=9)
    C.GROUPS = groups
    db = DB(url)
    eng = Engine(db, C)
    p = feed.prices
    for t in range(C.FORMATION_DAYS, len(p)):
        eng.process_day(p.iloc[: t + 1])
    # Running the same day twice must not double count.
    before = len(db.frame(daily_pnl))
    eng.process_day(p)
    assert len(db.frame(daily_pnl)) == before
    pnl = db.frame(daily_pnl)
    tr = db.frame(trades)
    assert len(tr) > 0
    closed = tr[tr.action == "CLOSE"]
    # Equity bookkeeping: final equity = capital + sum of daily P&L
    assert abs(pnl["equity"].iloc[-1] - (C.CAPITAL + pnl["pnl"].sum())) < 1e-6
    # Every spread position is long one side and short the other
    opens = tr[tr.action.str.startswith("OPEN")]
    import json
    for legs in opens["legs"]:
        signs = {np.sign(leg["shares"]) for leg in json.loads(legs)}
        assert signs == {1.0, -1.0}
    return closed


def test_engine_end_to_end_sqlite(tmp_path):
    _run_engine(f"sqlite:///{tmp_path}/t.db")


@pytest.mark.skipif(not os.environ.get("TEST_DATABASE_URL"), reason="no PostgreSQL configured")
def test_engine_end_to_end_postgres():
    from sqlalchemy import text
    url = os.environ["TEST_DATABASE_URL"]
    db = DB(url)
    with db.engine.begin() as c:
        for t in ("selections", "spread_history", "signals", "trades", "positions", "daily_pnl"):
            c.execute(text(f"TRUNCATE {t}"))
    _run_engine(url)
