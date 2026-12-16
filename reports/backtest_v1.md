> Version 1, kept for the record: open trades were force closed when their spread dropped out of the monthly selection. See backtest.md for the current version.

# Walk forward backtest, 3 years

> Spreads are re-selected every month using only the trailing year of data, so every trade is out of sample. Costs of 2 bps per leg are included.

## Performance

| Metric | Value |
|---|---|
| Period | 2023-12-08 to 2026-12-14 (756 trading days) |
| Total return | -2.1% |
| Annualized return | -0.7% |
| Annualized volatility | 3.2% |
| Sharpe ratio | -0.22 |
| Max drawdown | -5.3% |
| Average gross / net exposure | $18,471 / $821 |
| Today gross / net exposure | $0 / $0 |
| Closed trades | 64 |
| Win rate | 51.6% |
| Average holding period | 10.2 days |


### Exits by reason

| Reason | Trades | Total P&L | Avg P&L |
|---|---|---|---|
| deselected | 34 | $-7,842 | $-231 |
| reverted | 20 | $9,344 | $467 |
| time_stop | 10 | $-3,573 | $-357 |


## Spreads currently selected

| Spread | Group | Test | Weights on log price | ADF p-value | Half-life (days) |
|---|---|---|---|---|---|
| TLT/IEF | treasuries | engle_granger | TLT +1.00, IEF -1.83 | 0.005 | 9.2 |
| XOM/CVX/COP | oil_majors | johansen | XOM +1.00, CVX -1.81, COP +0.84 | 0.012 | 5.4 |

## Open positions

None.

## Last 10 closed trades

| Date | Spread | Reason | Days | P&L |
|---|---|---|---|---|
| 2026-08-06 | JPM/BAC | time_stop | 10 | $-19 |
| 2026-08-10 | COIN/ETH-USD | deselected | 8 | $-379 |
| 2026-09-09 | GLD/SLV/GDX | deselected | 22 | $-904 |
| 2026-09-09 | GDX/GLD | deselected | 21 | $-1,026 |
| 2026-09-25 | JPM/BAC/WFC | time_stop | 9 | $-160 |
| 2026-09-28 | JPM/BAC | time_stop | 10 | $-200 |
| 2026-10-08 | JPM/BAC/WFC | deselected | 5 | $-58 |
| 2026-10-08 | JPM/BAC | deselected | 5 | $-30 |
| 2026-10-27 | ETH-USD/IBIT/MSTR | time_stop | 11 | $-87 |
| 2026-11-04 | ETH-USD/IBIT/MSTR | reverted | 4 | $768 |
