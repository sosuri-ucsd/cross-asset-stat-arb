"""Finding spreads that snap back: cointegration tests, hedge ratios and half-lives.

Two prices can each wander anywhere (a random walk) and still be tied together, like a
person walking a dog on a leash. Each one wanders, but the distance between them keeps
getting pulled back. That distance is the spread, and "cointegrated" means it is
stationary: it has a stable average it keeps returning to.

* Pairs use the Engle-Granger test: regress log(Y) on log(X), then test whether the
  leftover (the residual) is stationary.
* Baskets of three use the Johansen test, which finds the best mix of several assets
  at once.

Everything works on log prices, so a weight is "dollars of that asset per dollar of
the spread", which turns straight into proportional long and short positions.
"""
from __future__ import annotations

import itertools
import math
import warnings
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.stattools import adfuller, coint
from statsmodels.tsa.vector_ar.vecm import coint_johansen


def adf_pvalue(x) -> float:
    """Augmented Dickey-Fuller p-value. Small p means the series looks stationary."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return float(adfuller(np.asarray(x, dtype=float), autolag="AIC")[1])


@dataclass
class Spread:
    assets: list[str]
    weights: list[float]          # weight on each asset's log price; first asset is +1
    method: str                   # "engle_granger" or "johansen"
    pvalue: float                 # selection test p-value (or 0 when Johansen passes)
    adf_pvalue: float             # ADF p-value of the spread over the formation window
    half_life: float              # trading days for a gap to shrink by half
    group: str = ""
    id: str = field(init=False)

    def __post_init__(self):
        self.id = "/".join(self.assets)

    def value(self, log_prices: pd.DataFrame) -> pd.Series:
        """Spread = sum of weight x log price. Only its ups and downs matter, not its level."""
        return log_prices[self.assets] @ np.array(self.weights)


def half_life(spread: pd.Series) -> float:
    """How fast the spread mean reverts.

    Fit  change_t = a + b * spread_{t-1}.  If b is negative the spread is pulled back
    toward its mean; the gap shrinks by a factor (1 + b) each day, so it halves after
    ln(0.5) / ln(1 + b) days. Returns inf when there is no pull back at all.
    """
    s = spread.dropna()
    lag, diff = s.shift(1).iloc[1:], s.diff().iloc[1:]
    b = sm.OLS(diff.values, sm.add_constant(lag.values)).fit().params[1]
    if b >= 0 or b <= -1:
        return math.inf
    return math.log(0.5) / math.log(1 + b)


def hedge_ratio(log_y: pd.Series, log_x: pd.Series) -> float:
    """OLS slope of log(Y) on log(X): how many dollars of X offset one dollar of Y."""
    return float(sm.OLS(log_y.values, sm.add_constant(log_x.values)).fit().params[1])


def engle_granger_pair(log_p: pd.DataFrame, a: str, b: str) -> Spread | None:
    """Engle-Granger in both directions; keep the stronger one."""
    best = None
    for y, x in ((a, b), (b, a)):
        p = coint(log_p[y], log_p[x], trend="c")[1]
        if best is None or p < best[0]:
            best = (p, y, x)
    p, y, x = best
    beta = hedge_ratio(log_p[y], log_p[x])
    if beta <= 0:                       # a pair should be long one, short the other
        return None
    sp = Spread([y, x], [1.0, -beta], "engle_granger", p, np.nan, np.nan)
    return _finish(sp, log_p)


def johansen_basket(log_p: pd.DataFrame, names: tuple[str, ...], conf_col: int = 1) -> Spread | None:
    """Johansen trace test: is there at least one stationary mix of these assets?"""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")      # numerical noise can add tiny imaginary parts
        res = coint_johansen(log_p[list(names)].values, det_order=0, k_ar_diff=1)
    if np.real(res.lr1[0]) <= res.cvt[0, conf_col]:
        return None
    w = np.real(res.evec[:, 0])
    w = w / w[0]                        # scale so the first asset has weight +1
    sp = Spread(list(names), [float(v) for v in w], "johansen", 0.0, np.nan, np.nan)
    return _finish(sp, log_p)


def _finish(sp: Spread, log_p: pd.DataFrame) -> Spread:
    s = sp.value(log_p)
    sp.adf_pvalue = adf_pvalue(s)
    sp.half_life = half_life(s)
    return sp


def is_stable(sp: Spread, log_p: pd.DataFrame, stability_p: float) -> bool:
    """The relationship must still hold in the most recent half of the window, not just
    on average. This drops pairs that were tied together last year but broke up since."""
    recent = sp.value(log_p.iloc[len(log_p) // 2:])
    return adf_pvalue(recent) < stability_p


def select_spreads(prices: pd.DataFrame, groups: dict[str, list[str]], cfg) -> list[Spread]:
    """Run every test inside every group and return the best spreads, best first."""
    log_p = np.log(prices.dropna(axis=1, how="any"))
    found: list[Spread] = []
    for g, names in groups.items():
        names = [n for n in names if n in log_p.columns]
        for a, b in itertools.combinations(names, 2):
            sp = engle_granger_pair(log_p, a, b)
            if sp and sp.pvalue < cfg.PAIR_PVALUE:
                sp.group = g
                found.append(sp)
        for trio in itertools.combinations(names, 3):
            sp = johansen_basket(log_p, trio, cfg.JOHANSEN_CONF)
            if sp:
                sp.group = g
                found.append(sp)
    keep = [sp for sp in found
            if cfg.MIN_HALF_LIFE <= sp.half_life <= cfg.MAX_HALF_LIFE and is_stable(sp, log_p, cfg.STABILITY_PVALUE)]
    keep.sort(key=lambda sp: (sp.adf_pvalue, sp.half_life))
    return keep[: cfg.MAX_SPREADS]
