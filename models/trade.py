"""
models/trade.py — Trade Class
==============================
Handles opening, closing, stop-loss/take-profit and history.
Works with both SQLite and MySQL via the Database placeholder() method.
"""

from database import Database


class Trade:
    db = Database()

    def __init__(self, id, user_id, symbol, action, shares,
                 price, stop_loss, take_profit, status, opened_at, closed_at, pnl):
        self.id          = id
        self.user_id     = user_id
        self.symbol      = symbol
        self.action      = action
        self.shares      = shares
        self.price       = price
        self.stop_loss   = stop_loss
        self.take_profit = take_profit
        self.status      = status
        self.opened_at   = opened_at
        self.closed_at   = closed_at
        self.pnl         = pnl

    @classmethod
    def open(cls, user, stock, action, shares, stop_loss=None, take_profit=None):
        cost = round(shares * stock.price, 2)
        if cost > user.balance:
            return None, f"Not enough balance. Need ${cost:.2f}, have ${user.balance:.2f}"
        if shares <= 0:
            return None, "Shares must be greater than zero"

        user.update_balance(user.balance - cost)
        conn = cls.db.connect()
        p    = cls.db.placeholder()
        try:
            cur = conn.cursor()
            cur.execute(f"""
                INSERT INTO trades
                  (user_id, symbol, action, shares, price, stop_loss, take_profit, status)
                VALUES ({p},{p},{p},{p},{p},{p},{p},'OPEN')
            """, (user.id, stock.symbol, action, shares,
                  stock.price, stop_loss, take_profit))
            conn.commit()
            trade_id = cur.lastrowid
        finally:
            conn.close()

        t = cls(trade_id, user.id, stock.symbol, action, shares,
                stock.price, stop_loss, take_profit, "OPEN", None, None, 0)
        return t, None

    @classmethod
    def close(cls, trade_id, user, current_price):
        conn = cls.db.connect()
        p    = cls.db.placeholder()
        cur  = conn.cursor()
        cur.execute(
            f"SELECT * FROM trades WHERE id={p} AND user_id={p} AND status='OPEN'",
            (trade_id, user.id)
        )
        row = cur.fetchone()
        if not row:
            conn.close()
            return None, "Trade not found or already closed"

        entry  = row["price"]
        shares = row["shares"]
        action = row["action"]

        pnl = round((current_price - entry) * shares, 2) if action == "BUY" \
              else round((entry - current_price) * shares, 2)

        user.update_balance(user.balance + round(shares * current_price, 2))

        cur.execute(
            f"UPDATE trades SET status='CLOSED', closed_at=NOW(), pnl={p} WHERE id={p}",
            (pnl, trade_id)
        ) if cls.db.use_mysql else cur.execute(
            f"UPDATE trades SET status='CLOSED', closed_at=datetime('now'), pnl={p} WHERE id={p}",
            (pnl, trade_id)
        )
        conn.commit()
        conn.close()
        return pnl, None

    @classmethod
    def check_stops(cls, user, prices):
        conn  = cls.db.connect()
        p     = cls.db.placeholder()
        cur   = conn.cursor()
        cur.execute(
            f"SELECT * FROM trades WHERE user_id={p} AND status='OPEN'", (user.id,)
        )
        rows      = cur.fetchall()
        conn.close()
        triggered = []
        for row in rows:
            cp = prices.get(row["symbol"])
            if not cp:
                continue
            hit, reason = False, ""
            if row["stop_loss"] and cp <= row["stop_loss"]:
                hit, reason = True, "Stop-loss triggered"
            elif row["take_profit"] and cp >= row["take_profit"]:
                hit, reason = True, "Take-profit triggered"
            if hit:
                pnl, _ = cls.close(row["id"], user, cp)
                triggered.append({"symbol": row["symbol"], "reason": reason, "pnl": pnl})
        return triggered

    @classmethod
    def get_open(cls, user_id):
        conn = cls.db.connect()
        p    = cls.db.placeholder()
        cur  = conn.cursor()
        cur.execute(
            f"SELECT * FROM trades WHERE user_id={p} AND status='OPEN' ORDER BY opened_at DESC",
            (user_id,)
        )
        rows = cur.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @classmethod
    def get_history(cls, user_id, limit=30):
        conn = cls.db.connect()
        p    = cls.db.placeholder()
        cur  = conn.cursor()
        cur.execute(
            f"SELECT * FROM trades WHERE user_id={p} ORDER BY opened_at DESC LIMIT {p}",
            (user_id, limit)
        )
        rows = cur.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @classmethod
    def save_quiz_score(cls, user_id, score):
        conn = cls.db.connect()
        p    = cls.db.placeholder()
        conn.execute(
            f"INSERT INTO quiz_scores (user_id, score) VALUES ({p},{p})",
            (user_id, score)
        )
        conn.commit()
        conn.close()
