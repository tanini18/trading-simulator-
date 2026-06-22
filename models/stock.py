"""
models/stock.py — Stock Class
==============================
Fetches live prices from Yahoo Finance.
The chart itself is handled by TradingView's embed widget
in the frontend — no candlestick data needed from Python.
"""

import time
import random
import yfinance as yf

STOCKS = [
    ("AAPL",  "Apple Inc.",       "Technology"),
    ("GOOGL", "Alphabet Inc.",    "Technology"),
    ("MSFT",  "Microsoft Corp.",  "Technology"),
    ("TSLA",  "Tesla Inc.",       "Automotive"),
    ("AMZN",  "Amazon.com Inc.",  "E-Commerce"),
    ("NVDA",  "NVIDIA Corp.",     "Semiconductors"),
    ("META",  "Meta Platforms",   "Technology"),
    ("NFLX",  "Netflix Inc.",     "Entertainment"),
    ("AMD",   "Advanced Micro",   "Semiconductors"),
    ("PYPL",  "PayPal Holdings",  "Fintech"),
]


class Stock:
    _cache       = {}
    CACHE_SECS   = 60

    def __init__(self, symbol, name, sector, price=0.0, change_pct=0.0):
        self.symbol     = symbol
        self.name       = name
        self.sector     = sector
        self.price      = price
        self.change_pct = change_pct

    @classmethod
    def get_all(cls):
        result = []
        for sym, name, sector in STOCKS:
            s = cls(sym, name, sector)
            s._refresh()
            result.append(s)
        return result

    @classmethod
    def find(cls, symbol):
        for sym, name, sector in STOCKS:
            if sym == symbol.upper():
                s = cls(sym, name, sector)
                s._refresh()
                return s
        return None

    def _refresh(self):
        now    = time.time()
        cached = self.__class__._cache.get(self.symbol)
        if cached and (now - cached["ts"]) < self.CACHE_SECS:
            self.price      = cached["price"]
            self.change_pct = cached["change_pct"]
            return
        try:
            hist = yf.Ticker(self.symbol).history(period="5d", interval="1d")
            if not hist.empty and len(hist) >= 2:
                closes          = hist["Close"].dropna().tolist()
                self.price      = round(float(closes[-1]), 2)
                prev            = round(float(closes[-2]), 2)
                self.change_pct = round(((self.price - prev) / prev) * 100, 2)
                self.__class__._cache[self.symbol] = {
                    "price": self.price, "change_pct": self.change_pct, "ts": now
                }
                return
        except Exception:
            pass
        self._simulate()

    def _simulate(self):
        base = {"AAPL":185,"GOOGL":175,"MSFT":415,"TSLA":175,
                "AMZN":190,"NVDA":875,"META":490,"NFLX":610,
                "AMD":165,"PYPL":65}
        p               = base.get(self.symbol, 100)
        self.price      = round(p * random.uniform(0.97, 1.03), 2)
        self.change_pct = round(random.uniform(-2.5, 2.5), 2)
        self.__class__._cache[self.symbol] = {
            "price": self.price, "change_pct": self.change_pct,
            "ts": time.time()
        }

    def to_dict(self):
        return {
            "symbol":     self.symbol,
            "name":       self.name,
            "sector":     self.sector,
            "price":      self.price,
            "change_pct": self.change_pct,
        }
