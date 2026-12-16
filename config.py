"""Universe, statistical test settings, trading rules and database location."""
import os

# Candidate groups. We only test pairs and baskets INSIDE a group, where there is an
# economic reason for prices to move together. Testing every pair of everything finds
# lots of fake relationships by pure chance (the multiple testing problem).
GROUPS = {
    "beverages":      ["KO", "PEP", "KDP"],
    "oil_majors":     ["XOM", "CVX", "COP", "XLE"],
    "payments":       ["V", "MA", "AXP"],
    "home_improve":   ["HD", "LOW"],
    "big_banks":      ["JPM", "BAC", "C", "WFC"],
    "inv_banks":      ["GS", "MS"],
    "precious_metal": ["GLD", "SLV", "GDX"],
    "commodity_fx":   ["EWA", "EWC", "EWZ"],      # Australia, Canada, Brazil country ETFs
    "us_index":       ["SPY", "QQQ", "IWM", "DIA"],
    "treasuries":     ["IEF", "TLT", "AGG"],
    "crypto":         ["BTC-USD", "ETH-USD", "IBIT", "COIN", "MSTR"],
}
UNIVERSE = sorted({t for g in GROUPS.values() for t in g})

# --- Selection (runs on a trailing formation window) --------------------------
FORMATION_DAYS = 252          # one trading year of history used to pick spreads
RESELECT_EVERY = 21           # re-run the tests about once a month
PAIR_PVALUE = 0.05            # Engle-Granger cointegration test cutoff
STABILITY_PVALUE = 0.10       # ADF test on the spread in the most recent half of the window
JOHANSEN_CONF = 1             # 0 = 90%, 1 = 95%, 2 = 99% critical value column
MIN_HALF_LIFE, MAX_HALF_LIFE = 2, 40   # trading days; too fast is noise, too slow ties up capital
MAX_SPREADS = 10              # trade at most this many spreads at once

# --- Signals -------------------------------------------------------------------
Z_WINDOW = 60                 # rolling window for spread mean and standard deviation
ENTRY_Z = 2.0                 # enter when the spread is 2 standard deviations from its mean
EXIT_Z = 0.5                  # exit once it is back within half a standard deviation
STOP_Z = 4.0                  # give up if it keeps running away
MAX_HOLD_MULT = 3             # also exit after 3 half-lives

# --- Portfolio -----------------------------------------------------------------
CAPITAL = 100_000.0
TARGET_DAILY_VOL_PER_SPREAD = 0.002   # each spread sized to about 0.2% of capital daily P&L swing
MAX_GROSS_PER_SPREAD = 0.25           # cap gross dollars in one spread at 25% of capital
COST_BPS = 2.0                        # trading cost per leg, in basis points

# --- Storage -------------------------------------------------------------------
# PostgreSQL when DATABASE_URL is set, for example
#   postgresql+psycopg://user:pass@localhost:5432/statarb
# otherwise a local SQLite file so the project runs with zero setup.
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///ledger/statarb.db")
REPORT_DIR = "reports"
