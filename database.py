"""Storage: every selection, spread reading, signal, trade, open position and daily P&L.

Written with SQLAlchemy Core so the same code talks to PostgreSQL (what the scheduled
live run uses) or a local SQLite file (zero setup for trying it out). Pick one with the
DATABASE_URL setting in config.py.
"""
from __future__ import annotations

import json
import os

import pandas as pd
from sqlalchemy import (Boolean, Column, Date, Float, Integer, MetaData, String, Table, Text,
                        create_engine, delete, insert, select, update)

meta = MetaData()

selections = Table(
    "selections", meta,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("formed_on", Date, nullable=False),
    Column("spread_id", String(120), nullable=False),
    Column("grp", String(40)),
    Column("assets", Text), Column("weights", Text),            # JSON lists
    Column("method", String(20)), Column("pvalue", Float), Column("adf_pvalue", Float),
    Column("half_life", Float), Column("active", Boolean, default=True))

spread_history = Table(
    "spread_history", meta,
    Column("date", Date, primary_key=True), Column("spread_id", String(120), primary_key=True),
    Column("value", Float), Column("z", Float))

signals = Table(
    "signals", meta,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("date", Date), Column("spread_id", String(120)), Column("z", Float), Column("action", String(20)))

trades = Table(
    "trades", meta,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("date", Date), Column("spread_id", String(120)), Column("action", String(20)),
    Column("reason", String(30)), Column("z", Float), Column("legs", Text),
    Column("gross", Float), Column("cost", Float), Column("pnl", Float), Column("days_held", Integer))

positions = Table(
    "positions", meta,
    Column("spread_id", String(120), primary_key=True),
    Column("side", Integer), Column("entry_date", Date), Column("entry_z", Float), Column("half_life", Float),
    Column("assets", Text), Column("weights", Text),              # JSON lists: the spread being traded
    Column("shares", Text), Column("last_prices", Text),          # JSON dicts
    Column("gross", Float), Column("pnl", Float), Column("days_held", Integer))

daily_pnl = Table(
    "daily_pnl", meta,
    Column("date", Date, primary_key=True), Column("pnl", Float), Column("equity", Float),
    Column("gross_exposure", Float), Column("net_exposure", Float), Column("n_positions", Integer))


class DB:
    def __init__(self, url: str):
        if url.startswith("sqlite:///"):
            os.makedirs(os.path.dirname(url.replace("sqlite:///", "")) or ".", exist_ok=True)
        self.engine = create_engine(url, future=True)
        meta.create_all(self.engine)

    # -------- generic helpers --------
    def insert(self, table: Table, rows: list[dict] | dict) -> None:
        rows = rows if isinstance(rows, list) else [rows]
        if rows:
            with self.engine.begin() as c:
                c.execute(insert(table), rows)

    def frame(self, table: Table) -> pd.DataFrame:
        with self.engine.connect() as c:
            return pd.read_sql(select(table), c)

    # -------- selections --------
    def active_spreads(self) -> pd.DataFrame:
        with self.engine.connect() as c:
            df = pd.read_sql(select(selections).where(selections.c.active.is_(True)), c)
        for col in ("assets", "weights"):
            df[col] = df[col].apply(json.loads)
        return df

    def replace_selection(self, formed_on, spreads) -> None:
        with self.engine.begin() as c:
            c.execute(update(selections).values(active=False))
            if spreads:
                c.execute(insert(selections), [{
                    "formed_on": formed_on, "spread_id": s.id, "grp": s.group,
                    "assets": json.dumps(s.assets), "weights": json.dumps(s.weights),
                    "method": s.method, "pvalue": s.pvalue, "adf_pvalue": s.adf_pvalue,
                    "half_life": s.half_life, "active": True} for s in spreads])

    # -------- positions --------
    def open_positions(self) -> pd.DataFrame:
        with self.engine.connect() as c:
            df = pd.read_sql(select(positions), c)
        for col in ("assets", "weights", "shares", "last_prices"):
            df[col] = df[col].apply(json.loads)
        return df

    def upsert_position(self, row: dict) -> None:
        row = dict(row, **{k: json.dumps(row[k]) for k in ("assets", "weights", "shares", "last_prices")})
        with self.engine.begin() as c:
            c.execute(delete(positions).where(positions.c.spread_id == row["spread_id"]))
            c.execute(insert(positions), [row])

    def remove_position(self, spread_id: str) -> None:
        with self.engine.begin() as c:
            c.execute(delete(positions).where(positions.c.spread_id == spread_id))

    # -------- P&L --------
    def last_equity(self, default: float) -> float:
        with self.engine.connect() as c:
            row = c.execute(select(daily_pnl.c.equity).order_by(daily_pnl.c.date.desc()).limit(1)).first()
        return float(row[0]) if row else default

    def already_done(self, day) -> bool:
        with self.engine.connect() as c:
            return c.execute(select(daily_pnl.c.date).where(daily_pnl.c.date == day)).first() is not None
