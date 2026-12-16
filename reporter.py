"""Automated performance report: Sharpe, drawdown, exposure, trade stats, charts."""
from __future__ import annotations

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from database import DB, daily_pnl, spread_history, trades  # noqa: E402


def performance(pnl: pd.DataFrame, capital: float) -> dict:
    if pnl.empty:
        return {}
    eq = pnl.set_index("date")["equity"]
    rets = pnl.set_index("date")["pnl"] / capital
    peak = eq.cummax()
    dd = (eq - peak) / peak
    sd = rets.std()
    years = max(len(rets) / 252, 1e-9)
    return {
        "days": len(rets),
        "total_return": eq.iloc[-1] / capital - 1,
        "annual_return": (eq.iloc[-1] / capital) ** (1 / years) - 1 if len(rets) > 20 else float("nan"),
        "annual_vol": sd * math.sqrt(252),
        "sharpe": rets.mean() / sd * math.sqrt(252) if sd > 0 else float("nan"),
        "max_drawdown": dd.min(),
        "avg_gross": pnl["gross_exposure"].mean(),
        "avg_net": pnl["net_exposure"].mean(),
        "last_gross": pnl["gross_exposure"].iloc[-1],
        "last_net": pnl["net_exposure"].iloc[-1],
        "equity": eq.iloc[-1],
    }


def _p(x, kind="pct"):
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
        return "n/a"
    return {"pct": f"{x * 100:.1f}%", "usd": f"${x:,.0f}", "num": f"{x:.2f}"}[kind]


def write_report(db: DB, capital: float, out_dir: str, name: str, title: str, note: str = "") -> str:
    os.makedirs(os.path.join(out_dir, "charts"), exist_ok=True)
    pnl = db.frame(daily_pnl).sort_values("date")
    tr = db.frame(trades)
    sh = db.frame(spread_history)
    sel = db.active_spreads()
    pos = db.open_positions()
    perf = performance(pnl, capital)
    closed = tr[tr.action == "CLOSE"]

    if not pnl.empty:
        fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 5.5), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
        d = pd.to_datetime(pnl["date"])
        a1.plot(d, pnl["equity"])
        a1.set_ylabel("Equity, $")
        a1.set_title(title)
        a2.fill_between(d, pnl["gross_exposure"], alpha=0.3, label="Gross exposure")
        a2.plot(d, pnl["net_exposure"], label="Net exposure", lw=1)
        a2.set_ylabel("$")
        a2.legend(loc="upper left", fontsize=8)
        fig.autofmt_xdate()
        fig.tight_layout()
        fig.savefig(os.path.join(out_dir, "charts", f"{name}_equity.png"), dpi=110)
        plt.close(fig)

    # z-score chart for the spreads held most often, to show mean reversion in action.
    if not closed.empty and not sh.empty:
        top = closed["spread_id"].value_counts().head(3).index
        fig, axes = plt.subplots(len(top), 1, figsize=(9, 2.2 * len(top)), squeeze=False)
        for ax, sid in zip(axes[:, 0], top):
            s = sh[sh.spread_id == sid].sort_values("date")
            ax.plot(pd.to_datetime(s["date"]), s["z"], lw=1)
            for lvl in (2, -2):
                ax.axhline(lvl, color="red", lw=0.7, ls="--")
            ax.axhline(0, color="grey", lw=0.7)
            ax.set_title(f"z-score: {sid}", fontsize=9)
        fig.tight_layout()
        fig.savefig(os.path.join(out_dir, "charts", f"{name}_zscores.png"), dpi=110)
        plt.close(fig)

    L = [f"# {title}", ""]
    if note:
        L += [f"> {note}", ""]
    if perf:
        L += ["## Performance", "", "| Metric | Value |", "|---|---|",
              f"| Period | {pnl['date'].iloc[0]} to {pnl['date'].iloc[-1]} ({perf['days']} trading days) |",
              f"| Total return | {_p(perf['total_return'])} |",
              f"| Annualized return | {_p(perf['annual_return'])} |",
              f"| Annualized volatility | {_p(perf['annual_vol'])} |",
              f"| Sharpe ratio | {_p(perf['sharpe'], 'num')} |",
              f"| Max drawdown | {_p(perf['max_drawdown'])} |",
              f"| Average gross / net exposure | {_p(perf['avg_gross'], 'usd')} / {_p(perf['avg_net'], 'usd')} |",
              f"| Today gross / net exposure | {_p(perf['last_gross'], 'usd')} / {_p(perf['last_net'], 'usd')} |",
              f"| Closed trades | {len(closed)} |",
              f"| Win rate | {_p((closed.pnl > 0).mean() if len(closed) else float('nan'))} |",
              f"| Average holding period | {closed.days_held.mean():.1f} days |" if len(closed) else "| Average holding period | n/a |",
              "", f"![equity](charts/{name}_equity.png)", ""]
        if len(closed):
            by = closed.groupby("reason")["pnl"].agg(["count", "sum", "mean"])
            L += ["### Exits by reason", "", "| Reason | Trades | Total P&L | Avg P&L |", "|---|---|---|---|"]
            for r, row in by.iterrows():
                L.append(f"| {r} | {int(row['count'])} | {_p(row['sum'], 'usd')} | {_p(row['mean'], 'usd')} |")
            L += ["", f"![z-scores](charts/{name}_zscores.png)", ""]
    L += ["## Spreads currently selected", ""]
    if sel.empty:
        L.append("None passed the tests on the latest formation window.")
    else:
        L += ["| Spread | Group | Test | Weights on log price | ADF p-value | Half-life (days) |", "|---|---|---|---|---|---|"]
        for r in sel.itertuples(index=False):
            w = ", ".join(f"{a} {x:+.2f}" for a, x in zip(r.assets, r.weights))
            L.append(f"| {r.spread_id} | {r.grp} | {r.method} | {w} | {r.adf_pvalue:.3f} | {r.half_life:.1f} |")
    L += ["", "## Open positions", ""]
    if pos.empty:
        L.append("None.")
    else:
        L += ["| Spread | Side | Since | Entry z | Legs (shares) | P&L |", "|---|---|---|---|---|---|"]
        for r in pos.itertuples(index=False):
            legs = ", ".join(f"{t} {s:+.1f}" for t, s in r.shares.items())
            L.append(f"| {r.spread_id} | {'long' if r.side == 1 else 'short'} spread | {r.entry_date} | "
                     f"{r.entry_z:+.2f} | {legs} | {_p(r.pnl, 'usd')} |")
    if len(closed):
        L += ["", "## Last 10 closed trades", "", "| Date | Spread | Reason | Days | P&L |", "|---|---|---|---|---|"]
        for r in closed.sort_values("date").tail(10).itertuples(index=False):
            L.append(f"| {r.date} | {r.spread_id} | {r.reason} | {r.days_held} | {_p(r.pnl, 'usd')} |")
    text = "\n".join(L) + "\n"
    with open(os.path.join(out_dir, f"{name}.md"), "w") as f:
        f.write(text)
    return text

