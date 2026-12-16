"""The daily engine: re-select spreads, mark positions, size and place trades, log P&L.

The same `process_day` runs in the live job (once a day, state kept in the database)
and in the backtest (once per historical day, fresh database). Because both share one
code path, the backtest cannot quietly use information the live system would not have:
on each day it only sees prices up to and including that day.

Position sizing (volatility scaling)
------------------------------------
Each spread is a basket of dollar weights w (for a pair: +$1 of Y, -$beta of X).
If we hold N units, daily P&L swings by about N x sigma, where sigma is the standard
deviation of the spread's daily change. We pick N so that swing is 0.2% of capital:

        N = 0.002 x capital / sigma

A calm spread gets a bigger position and a jumpy one a smaller position, so each spread
contributes roughly the same risk. Gross dollars per spread are capped at 25% of capital.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from cointegration import Spread, select_spreads
from database import DB, daily_pnl, signals, spread_history, trades
from signal_generator import entry_signal, exit_reason, zscore


class Engine:
    def __init__(self, db: DB, cfg):
        self.db, self.cfg = db, cfg

    # ------------------------------------------------------------------
    def process_day(self, prices: pd.DataFrame) -> dict:
        """`prices`: closes up to and including today, one column per ticker."""
        cfg, db = self.cfg, self.db
        today = prices.index[-1].date()
        if db.already_done(today):
            return {"date": today, "skipped": True}
        px_today = prices.iloc[-1]
        day_pnl, cost_today = 0.0, 0.0

        # 1. Mark open positions to today's prices.
        open_pos = {r.spread_id: r._asdict() for r in db.open_positions().itertuples(index=False)}
        for pos in open_pos.values():
            move = sum(sh * (px_today[t] - pos["last_prices"][t]) for t, sh in pos["shares"].items())
            pos["pnl"] += move
            pos["days_held"] += 1
            pos["last_prices"] = {t: float(px_today[t]) for t in pos["shares"]}
            day_pnl += move

        # 2. Re-select spreads about once a month, on the trailing formation window only.
        active = db.active_spreads()
        stale = active.empty or len(prices.loc[pd.Timestamp(active.formed_on.iloc[0]):]) > cfg.RESELECT_EVERY
        if stale and len(prices) >= cfg.FORMATION_DAYS:
            chosen = select_spreads(prices.tail(cfg.FORMATION_DAYS), cfg.GROUPS, cfg)
            db.replace_selection(today, chosen)
            active = db.active_spreads()

        spreads = [self._to_spread(r) for r in active.itertuples(index=False)]
        selected_ids = {s.id for s in spreads}
        log_p = np.log(prices)

        # 3. A spread that dropped out of this month's selection can't be entered again, but
        #    a trade already open in it keeps running under its own exit rules. (An earlier
        #    version force closed these; on real data those forced exits were the biggest
        #    source of losses, because they cut trades before the gap had time to close.)
        for pos in open_pos.values():
            if pos["spread_id"] not in selected_ids:
                spreads.append(Spread(list(pos["assets"]), list(pos["weights"]), "held", np.nan, np.nan,
                                      pos["half_life"]))

        # 4. Signals for each spread we either hold or may enter.
        for sp in spreads:
            if any(a not in prices.columns or pd.isna(px_today[a]) for a in sp.assets):
                continue
            s = sp.value(log_p).dropna()
            if len(s) < cfg.Z_WINDOW + 1:
                continue
            z = float(zscore(s, cfg.Z_WINDOW).iloc[-1])
            db.insert(spread_history, {"date": today, "spread_id": sp.id, "value": float(s.iloc[-1]), "z": z})

            if sp.id in open_pos:
                pos = open_pos[sp.id]
                why = exit_reason(pos["side"], z, pos["days_held"], pos["half_life"],
                                  cfg.EXIT_Z, cfg.STOP_Z, cfg.MAX_HOLD_MULT)
                if why:
                    cost_today += self._close(today, open_pos.pop(sp.id), px_today, z, why)
                    db.insert(signals, {"date": today, "spread_id": sp.id, "z": z, "action": f"EXIT_{why}"})
                continue

            side = entry_signal(z, cfg.ENTRY_Z, cfg.STOP_Z)
            if side and sp.id in selected_ids and len(open_pos) < cfg.MAX_SPREADS:
                daily_chg = s.diff().tail(cfg.Z_WINDOW).std()
                pos, cost = self._open(today, sp, side, z, daily_chg, px_today)
                open_pos[sp.id] = pos
                cost_today += cost
                db.insert(signals, {"date": today, "spread_id": sp.id, "z": z,
                                    "action": "BUY_SPREAD" if side == 1 else "SELL_SPREAD"})

        # 5. Save open positions and the day's portfolio numbers.
        for pos in open_pos.values():
            db.upsert_position(pos)
        dollars = [sh * px_today[t] for p in open_pos.values() for t, sh in p["shares"].items()]
        equity = db.last_equity(cfg.CAPITAL) + day_pnl - cost_today
        row = {"date": today, "pnl": day_pnl - cost_today, "equity": equity,
               "gross_exposure": float(np.sum(np.abs(dollars))) if dollars else 0.0,
               "net_exposure": float(np.sum(dollars)) if dollars else 0.0,
               "n_positions": len(open_pos)}
        db.insert(daily_pnl, row)
        return row

    # ------------------------------------------------------------------
    @staticmethod
    def _to_spread(r) -> Spread:
        sp = Spread(list(r.assets), list(r.weights), r.method, r.pvalue, r.adf_pvalue, r.half_life, r.grp)
        return sp

    def _open(self, today, sp: Spread, side: int, z: float, sigma: float, px: pd.Series):
        cfg = self.cfg
        w = np.array(sp.weights)
        units = cfg.TARGET_DAILY_VOL_PER_SPREAD * cfg.CAPITAL / max(sigma, 1e-6)
        units = min(units, cfg.MAX_GROSS_PER_SPREAD * cfg.CAPITAL / np.abs(w).sum())
        dollars = side * units * w
        shares = {a: float(d / px[a]) for a, d in zip(sp.assets, dollars)}
        gross = float(np.abs(dollars).sum())
        cost = gross * cfg.COST_BPS / 1e4
        legs = [{"ticker": a, "shares": shares[a], "price": float(px[a])} for a in sp.assets]
        self.db.insert(trades, {"date": today, "spread_id": sp.id, "action": "OPEN_LONG" if side == 1 else "OPEN_SHORT",
                                "reason": "entry", "z": z, "legs": _json(legs), "gross": gross, "cost": cost,
                                "pnl": None, "days_held": 0})
        pos = {"spread_id": sp.id, "side": side, "entry_date": today, "entry_z": z, "half_life": sp.half_life,
               "assets": list(sp.assets), "weights": [float(x) for x in sp.weights],
               "shares": shares, "last_prices": {a: float(px[a]) for a in sp.assets},
               "gross": gross, "pnl": -cost, "days_held": 0}
        return pos, cost

    def _close(self, today, pos: dict, px: pd.Series, z: float, reason: str) -> float:
        gross = float(sum(abs(sh * px[t]) for t, sh in pos["shares"].items()))
        cost = gross * self.cfg.COST_BPS / 1e4
        legs = [{"ticker": t, "shares": -sh, "price": float(px[t])} for t, sh in pos["shares"].items()]
        self.db.insert(trades, {"date": today, "spread_id": pos["spread_id"], "action": "CLOSE", "reason": reason,
                                "z": None if pd.isna(z) else z, "legs": _json(legs), "gross": gross, "cost": cost,
                                "pnl": pos["pnl"] - cost, "days_held": int(pos["days_held"])})
        self.db.remove_position(pos["spread_id"])
        return cost


def _json(x) -> str:
    import json
    return json.dumps(x)
