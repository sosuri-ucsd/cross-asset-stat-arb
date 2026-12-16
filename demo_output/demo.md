# Demo on a simulated market

> Fake prices built to contain mean reverting spreads. Shows the plumbing, not evidence of an edge.

## Performance

| Metric | Value |
|---|---|
| Period | 2023-12-20 to 2025-09-05 (448 trading days) |
| Total return | 34.1% |
| Annualized return | 18.0% |
| Annualized volatility | 3.6% |
| Sharpe ratio | 5.31 |
| Max drawdown | -0.9% |
| Average gross / net exposure | $36,132 / $-740 |
| Today gross / net exposure | $26,681 / $193 |
| Closed trades | 99 |
| Win rate | 94.9% |
| Average holding period | 6.4 days |

![equity](charts/demo_equity.png)

### Exits by reason

| Reason | Trades | Total P&L | Avg P&L |
|---|---|---|---|
| deselected | 9 | $1,338 | $149 |
| reverted | 75 | $31,870 | $425 |
| time_stop | 15 | $1,492 | $99 |

![z-scores](charts/demo_zscores.png)

## Spreads currently selected

| Spread | Group | Test | Weights on log price | ADF p-value | Half-life (days) |
|---|---|---|---|---|---|
| SIM_C3/SIM_C2 | simC | engle_granger | SIM_C3 +1.00, SIM_C2 -0.68 | 0.000 | 2.2 |
| SIM_C1/SIM_C2/SIM_C3 | simC | johansen | SIM_C1 +1.00, SIM_C2 -5.26, SIM_C3 +6.79 | 0.000 | 2.2 |
| SIM_A1/SIM_A2/SIM_A3 | simA | johansen | SIM_A1 +1.00, SIM_A2 -1.08, SIM_A3 -0.06 | 0.000 | 2.6 |
| SIM_A2/SIM_A1 | simA | engle_granger | SIM_A2 +1.00, SIM_A1 -0.94 | 0.000 | 2.6 |
| SIM_C1/SIM_C2 | simC | engle_granger | SIM_C1 +1.00, SIM_C2 -0.60 | 0.000 | 4.2 |
| SIM_C1/SIM_C3 | simC | engle_granger | SIM_C1 +1.00, SIM_C3 -0.87 | 0.000 | 3.6 |
| SIM_B1/SIM_B2 | simB | engle_granger | SIM_B1 +1.00, SIM_B2 -0.78 | 0.000 | 3.2 |
| SIM_A2/SIM_A3 | simA | engle_granger | SIM_A2 +1.00, SIM_A3 -1.06 | 0.004 | 5.0 |

## Open positions

| Spread | Side | Since | Entry z | Legs (shares) | P&L |
|---|---|---|---|---|---|
| SIM_A2/SIM_A3 | short spread | 2025-08-28 | +2.13 | SIM_A2 -120.7, SIM_A3 +44.7 | $-579 |

## Last 10 closed trades

| Date | Spread | Reason | Days | P&L |
|---|---|---|---|---|
| 2025-06-24 | SIM_A1/SIM_A2 | reverted | 2 | $487 |
| 2025-06-26 | SIM_A3/SIM_A2 | reverted | 4 | $371 |
| 2025-07-02 | SIM_B1/SIM_B2 | reverted | 3 | $595 |
| 2025-07-15 | SIM_C1/SIM_C2 | reverted | 2 | $568 |
| 2025-07-17 | SIM_A2/SIM_A1 | reverted | 4 | $527 |
| 2025-07-17 | SIM_A1/SIM_A2/SIM_A3 | reverted | 4 | $481 |
| 2025-07-22 | SIM_B1/SIM_B2 | reverted | 11 | $374 |
| 2025-08-15 | SIM_A1/SIM_A2/SIM_A3 | reverted | 7 | $504 |
| 2025-08-15 | SIM_A2/SIM_A1 | reverted | 9 | $402 |
| 2025-08-28 | SIM_C1/SIM_C2 | reverted | 6 | $440 |
