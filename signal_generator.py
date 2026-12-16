"""Turning a spread into trade decisions with z-scores.

z-score = (spread today - its recent average) / its recent standard deviation.
It answers: "how unusual is today's gap, in units of its normal wobble?"

    z <= -2   spread is unusually LOW  -> buy the spread (long the cheap leg, short the rich)
    z >= +2   spread is unusually HIGH -> sell the spread
    back within +-0.5                  -> take profit, the gap has closed
    past +-4 the wrong way              -> stop loss, the relationship may have broken
    held longer than 3 half-lives       -> time stop, it is not reverting as expected
"""
from __future__ import annotations

import pandas as pd


def zscore(spread: pd.Series, window: int) -> pd.Series:
    mean = spread.rolling(window).mean()
    std = spread.rolling(window).std()
    return (spread - mean) / std


def entry_signal(z: float, entry: float, stop: float) -> int:
    """+1 = buy the spread, -1 = sell the spread, 0 = do nothing."""
    if z <= -entry and z > -stop:
        return 1
    if z >= entry and z < stop:
        return -1
    return 0


def exit_reason(side: int, z: float, days_held: int, half_life: float,
                exit_z: float, stop_z: float, max_hold_mult: float) -> str | None:
    if side == 1 and z >= -exit_z or side == -1 and z <= exit_z:
        return "reverted"
    if side == 1 and z <= -stop_z or side == -1 and z >= stop_z:
        return "stop_loss"
    if days_held >= max_hold_mult * half_life:
        return "time_stop"
    return None
