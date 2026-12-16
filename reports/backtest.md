# Walk forward backtest, 3 years

> Spreads are re-selected every month using only the trailing year of data, so every trade is out of sample. Costs of 2 bps per leg are included.

## Performance

| Metric | Value |
|---|---|
| Period | 2023-12-08 to 2026-12-14 (756 trading days) |
| Total return | -4.7% |
| Annualized return | -1.6% |
| Annualized volatility | 3.8% |
| Sharpe ratio | -0.41 |
| Max drawdown | -7.9% |
| Average gross / net exposure | $28,650 / $949 |
| Today gross / net exposure | $0 / $0 |
| Closed trades | 64 |
| Win rate | 48.4% |
| Average holding period | 15.7 days |

![equity](charts/backtest_equity.png)

### Exits by reason

| Reason | Trades | Total P&L | Avg P&L |
|---|---|---|---|
| reverted | 31 | $12,401 | $400 |
| time_stop | 33 | $-17,071 | $-517 |

![z-scores](charts/backtest_zscores.png)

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
| 2026-09-08 | COIN/ETH-USD | time_stop | 28 | $-983 |
| 2026-09-09 | GDX/GLD | time_stop | 21 | $-1,026 |
| 2026-09-17 | GLD/SLV/GDX | time_stop | 28 | $-691 |
| 2026-09-25 | JPM/BAC/WFC | time_stop | 9 | $-160 |
| 2026-09-28 | JPM/BAC | time_stop | 10 | $-200 |
| 2026-10-14 | JPM/BAC/WFC | time_stop | 9 | $-633 |
| 2026-10-15 | JPM/BAC | time_stop | 10 | $-593 |
| 2026-10-27 | ETH-USD/IBIT/MSTR | time_stop | 11 | $-87 |
| 2026-11-04 | ETH-USD/IBIT/MSTR | reverted | 4 | $768 |
