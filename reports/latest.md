# Live paper portfolio

> Live paper trading on daily closes. Started December 2026.

## Performance

| Metric | Value |
|---|---|
| Period | 2026-12-14 to 2026-12-30 (11 trading days) |
| Total return | -0.0% |
| Annualized return | n/a |
| Annualized volatility | 0.2% |
| Sharpe ratio | -4.80 |
| Max drawdown | -0.0% |
| Average gross / net exposure | $13,612 / $-4,003 |
| Today gross / net exposure | $24,882 / $-7,365 |
| Closed trades | 0 |
| Win rate | n/a |
| Average holding period | n/a |

![equity](charts/latest_equity.png)

## Spreads currently selected

| Spread | Group | Test | Weights on log price | ADF p-value | Half-life (days) |
|---|---|---|---|---|---|
| CVX/COP | oil_majors | engle_granger | CVX +1.00, COP -0.84 | 0.001 | 6.2 |
| XOM/CVX/COP | oil_majors | johansen | XOM +1.00, CVX -1.67, COP +0.73 | 0.004 | 6.0 |
| TLT/IEF | treasuries | engle_granger | TLT +1.00, IEF -1.83 | 0.004 | 9.4 |

## Open positions

| Spread | Side | Since | Entry z | Legs (shares) | P&L |
|---|---|---|---|---|---|
| TLT/IEF | long spread | 2026-12-22 | -2.02 | TLT +110.6, IEF -178.1 | $-44 |
