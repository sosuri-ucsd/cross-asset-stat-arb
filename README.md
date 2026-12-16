# Cross-Asset Statistical Arbitrage Engine

Finds groups of equities, ETFs and crypto whose prices are tied together, waits for
the gap between them to stretch further than usual, then bets on the gap closing with
offsetting long and short positions. It runs a live paper portfolio every trading day,
sizes each position by its volatility, tracks exposure, Sharpe ratio and drawdown, and
logs every trade, spread reading and daily P&L to PostgreSQL.

No real money is traded.

## How it works

```mermaid
flowchart LR
    A[Daily closes<br/>stocks, ETFs, crypto] --> B[Monthly selection<br/>trailing 1 year only]
    B --> C[Engle-Granger for pairs<br/>Johansen for baskets of 3]
    C --> D[Keep if stationary in<br/>recent half too and<br/>half-life 2 to 40 days]
    D --> E[Daily z-score of<br/>each spread]
    E --> F{z past +-2?}
    F -- yes --> G[Open long/short legs<br/>sized by spread vol]
    G --> H{z back within +-0.5<br/>or stop or time limit?}
    H -- yes --> I[Close]
    G --> J[(PostgreSQL<br/>trades, spreads,<br/>positions, daily P&L)]
    I --> J
    J --> K[Report: Sharpe,<br/>drawdown, exposure]
```

1. **Universe.** Eleven groups of related assets (see `config.py`): beverages, oil majors,
   payment networks, banks, precious metals, commodity country ETFs, US index ETFs,
   Treasuries, and crypto (BTC, ETH, the IBIT Bitcoin ETF, Coinbase, MicroStrategy).
   Only assets inside the same group are tested against each other. Testing every pair
   of everything would "discover" hundreds of fake relationships by luck.
2. **Selection, once a month, on the past year only.**
   * Pairs: **Engle-Granger**. Regress log(Y) on log(X), giving the hedge ratio β, then
     test whether the leftover gap is stationary. Keep pairs with p < 0.05.
   * Baskets of three: **Johansen** trace test, which finds the best stationary mix of
     three assets at once (for example XOM, CVX and the XLE energy ETF).
   * **Stability check:** the spread must also pass an ADF stationarity test on just the
     most recent six months, so relationships that already broke are dropped.
   * **Half-life** between 2 and 40 days. Too fast is noise you can't trade, too slow ties
     up capital for months.
   * The ten strongest spreads (lowest ADF p-value) are traded.
3. **Signal.** For each spread, z = (today's spread − 60 day average) / 60 day standard
   deviation. Enter when |z| > 2, exit when |z| < 0.5. Stop out if |z| goes past 4 the wrong
   way, or after 3 half-lives with no reversion. If a spread fails the next monthly tests,
   any open trade in it is closed: the evidence behind the trade is gone.
4. **Proportional long/short legs.** A spread is a set of dollar weights on log prices,
   such as +$1 of KO and −$0.9 of PEP. Buying the spread means buying those weights,
   selling it means the reverse.
5. **Volatility scaled sizing.** Each spread's size is set so its typical daily P&L swing
   is 0.2% of the $100,000 paper capital: size = 0.002 × capital ÷ (daily std of the
   spread). Calm spreads get more dollars, jumpy ones fewer, so each carries about the
   same risk. Gross dollars per spread are capped at 25% of capital.
6. **Portfolio tracking.** Every day it marks all open legs to the close and records daily
   P&L, equity, gross exposure (total dollars long plus short) and net exposure (long minus
   short, which should hover near zero). Costs of 2 basis points per leg are charged on
   every entry and exit.
7. **Storage and reporting.** Everything goes into PostgreSQL through SQLAlchemy:
   `selections`, `spread_history`, `signals`, `trades`, `positions`, `daily_pnl`. The report
   computes annualized return, volatility, Sharpe ratio, max drawdown, win rate, holding
   period and exits by reason, with equity and z-score charts.

## The ideas behind it

| Idea | Plain English |
|---|---|
| Random walk | A price with no "home": tomorrow is today plus a random step. Most prices look like this. |
| Stationary | A series with a stable average it keeps coming back to. |
| Cointegration | Two or more random walks whose weighted gap is stationary. The dog and the owner on a leash. |
| Hedge ratio (β) | How many dollars of X offset one dollar of Y. From the regression of log(Y) on log(X). |
| ADF test | Augmented Dickey-Fuller: tests "this series is a random walk". A small p-value says it is not, so it mean reverts. |
| Johansen test | Cointegration test for several assets at once; returns the weights of the stationary mix. |
| Half-life | Days for a gap to shrink by half, from fitting Δspread = a + b·spread(t−1): half-life = ln 0.5 / ln(1 + b). |
| z-score | How unusual today's gap is, in units of its normal wobble. |
| Sharpe ratio | Average daily return ÷ its standard deviation × √252. Return per unit of risk. |
| Max drawdown | Worst fall from a peak in the equity curve. |

## Repository layout

| File | Job |
|---|---|
| `config.py` | Groups, test cutoffs, signal levels, sizing, database URL |
| `data_feed.py` | `YahooFeed` (daily closes for stocks, ETFs and crypto, aligned on trading days) and `SimulatedFeed` |
| `cointegration.py` | Engle-Granger, Johansen, ADF, half-life, stability filter, spread selection |
| `signal_generator.py` | z-score and the entry and exit rules |
| `portfolio_manager.py` | The daily engine: re-select, mark to market, size, open and close, log |
| `database.py` | PostgreSQL / SQLite schema and helpers (SQLAlchemy) |
| `reporter.py` | Sharpe, drawdown, exposure, trade stats, charts, Markdown report |
| `main.py` | `run` (one live day), `backtest` (walk forward on real data), `demo` (simulated) |
| `.github/workflows/daily.yml` | Live run each weekday after the close with a PostgreSQL service; the database is saved as `ledger/statarb.sql` |
| `.github/workflows/backtest.yml` | On demand walk forward backtest that writes `reports/backtest.md` |

## Run it

```bash
pip install -r requirements.txt

# Zero setup: logs to a local SQLite file
python main.py run

# With PostgreSQL
export DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/statarb
python main.py run

python main.py backtest --years 3   # walk forward on real prices
python main.py demo                 # offline, simulated prices
python -m pytest -q                 # tests (set TEST_DATABASE_URL to also test PostgreSQL)
```

## Results

* `reports/latest.md`: the live paper portfolio, updated every trading day since December 2026.
* `reports/backtest.md`: walk forward backtest on real prices. Spreads are chosen each month
  using only the year before, so every trade is out of sample, and costs are included.
* `demo_output/demo.md`: a run on simulated prices that were built to mean revert. It
  proves the plumbing works; its numbers say nothing about real markets.

## What the backtest found

Over three years of real prices (Dec 2023 to Dec 2026) the strategy lost a little: about
−2% in total, a Sharpe ratio of about −0.2 and a worst drawdown of about −5%, after costs.
Trades that reverted as expected made money (+$9.3k over 20 trades). The losses came from
relationships that broke: trades closed because the spread failed the next monthly test
(−$7.8k over 34 trades) or ran out of time (−$3.6k over 10 trades).

So plain daily close pairs trading on well known groups has no clear edge after costs.
That matches what research on pairs trading has found since the early 2000s: the easy
pairs got crowded. The value here is the engine (testing, sizing, risk tracking, logging),
not a money making signal. Ideas worth testing next, on fresh data rather than this
window: intraday prices, a regime filter that stands aside when correlations break, and
wider groups such as sector ETFs against their top holdings.

## Honest limitations

* Cointegration found in the past can break (mergers, a company changing business, a
  crypto ETF launching). The six month stability check and the stop loss reduce this but
  can't remove it.
* Even inside groups, testing many combinations means some selected spreads are luck.
* Daily closes only: crypto's "close" is taken at the same daily timestamp Yahoo uses,
  which is not exactly the 4 PM stock close.
* Fills at the closing price with a flat 2 bps cost. Shorting costs, borrow availability
  and crypto funding are ignored.
