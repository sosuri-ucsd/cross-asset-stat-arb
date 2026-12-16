"""Daily closing prices for equities, ETFs and crypto, lined up on the same dates.

* YahooFeed      live and historical prices from Yahoo Finance (free, no key).
* SimulatedFeed  fake but realistic prices for tests and the offline demo.

Both return a DataFrame: one row per trading day, one column per ticker.

Crypto trades every day, stocks only on weekdays. We keep only days when the US stock
market was open and use crypto's price at the same daily close, so every row compares
like with like.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


class YahooFeed:
    def __init__(self, anchor: str = "SPY"):
        import yfinance as yf
        self.yf, self.anchor = yf, anchor

    def closes(self, tickers: list[str], days: int) -> pd.DataFrame:
        import datetime as dt
        need = sorted(set(tickers) | {self.anchor})
        start = dt.date.today() - dt.timedelta(days=int(days * 1.6) + 10)
        end = dt.date.today() + dt.timedelta(days=1)          # include today's bar
        # threads=False: yfinance's shared cache can lock up when many downloads run at once.
        raw = self.yf.download(need, start=start.isoformat(), end=end.isoformat(), auto_adjust=True,
                               progress=False, threads=False)["Close"]
        raw.index = pd.to_datetime(raw.index).tz_localize(None).normalize()
        raw = raw[raw[self.anchor].notna()]          # stock market days only
        raw = raw.ffill(limit=3)                     # fill the odd missing print
        print("Last dates in data:", [str(d.date()) for d in raw.index[-3:]],
              "| missing today:", [t for t in tickers if pd.isna(raw[t].iloc[-1])])
        return raw[tickers].tail(days)


class SimulatedFeed:
    """Groups of fake assets that share a common trend plus a mean reverting wobble,
    and a few loners that are pure random walks (they should never be selected)."""

    def __init__(self, groups: dict[str, list[str]], n_days: int = 800, seed: int = 11,
                 start: str = "2023-01-02", loners: tuple[str, ...] = ()):
        rng = np.random.default_rng(seed)
        idx = pd.bdate_range(start, periods=n_days)
        cols = {}
        for g, names in groups.items():
            trend = np.cumsum(rng.normal(0.0003, 0.012, n_days))     # shared random walk
            for name in names:
                beta = rng.uniform(0.7, 1.4)
                theta = rng.uniform(0.05, 0.25)                    # speed of mean reversion
                ou = np.zeros(n_days)
                for t in range(1, n_days):
                    ou[t] = ou[t - 1] * (1 - theta) + rng.normal(0, 0.008)
                cols[name] = rng.uniform(20, 300) * np.exp(beta * trend + ou)
        for name in loners:
            cols[name] = rng.uniform(20, 300) * np.exp(np.cumsum(rng.normal(0.0002, 0.015, n_days)))
        self.prices = pd.DataFrame(cols, index=idx)
        self.day = n_days - 1

    def set_day(self, i: int) -> None:
        self.day = i

    def closes(self, tickers: list[str], days: int) -> pd.DataFrame:
        return self.prices[tickers].iloc[: self.day + 1].tail(days)
