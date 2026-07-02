# Cross-Asset Statistical Arbitrage Engine

A statistical arbitrage system that identifies cointegrated asset groups across equities, ETFs, and crypto, models their stationary spreads, and trades mean reversion as a live portfolio. All trades, signals, and performance metrics are stored in a MySQL database.

## How It Works

1. **Universe Selection** — Scans a defined asset universe (equities, ETFs, crypto) for candidate pairs and baskets
2. **Cointegration Testing** — Applies the Johansen cointegration test to identify groups of assets with stationary spread relationships
3. **Spread Modeling** — Fits spread models for each cointegrated basket; computes rolling z-scores to measure deviation from historical mean
4. **Signal Generation** — Enters proportional long/short positions when z-score crosses entry threshold; exits on mean reversion or stop-loss
5. **Portfolio Management** — Manages multiple simultaneous positions; tracks net exposure, turnover, Sharpe ratio, and drawdown at the portfolio level
6. **Database Logging** — Stores all trades, spreads, signals, and daily P&L in MySQL; generates automated daily performance reports

## Status

Active development. Cointegration engine and signal generation complete; live portfolio manager and MySQL integration in progress.

## Tech Stack

- Python
- NumPy, Pandas, SciPy, Matplotlib
- MySQL (position and trade logging)
- REST APIs (price data)

## Setup

```
pip install numpy pandas scipy matplotlib mysql-connector-python requests
```

Configure your MySQL connection and data API key in config.py.

## Disclaimer

For research and educational purposes only. All positions are simulated — no real money is traded.
