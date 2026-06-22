"""
models/user.py — User Class
=============================
Handles registration, login, JWT tokens and balance.
Works identically with both SQLite and MySQL.
"""

import bcrypt
import jwt
import datetime
from database import Database


class User:
    db = Database()

    def __init__(self, id, username, balance):
        self.id       = id
        self.username = username
        self.balance  = balance

    @classmethod
    def register(cls, username, plain_password):
        hashed = bcrypt.hashpw(plain_password.encode(), bcrypt.gensalt())
        conn   = cls.db.connect()
        p      = cls.db.placeholder()
        try:
            cur = conn.cursor()
            cur.execute(
                f"INSERT INTO users (username, password) VALUES ({p}, {p})",
                (username, hashed.decode())
            )
            conn.commit()
            # MySQL uses lastrowid, SQLite also uses lastrowid
            new_id = cur.lastrowid
            return cls(new_id, username, 10000.0)
        except Exception:
            raise ValueError("Username already taken")
        finally:
            conn.close()

    @classmethod
    def login(cls, username, plain_password):
        conn = cls.db.connect()
        p    = cls.db.placeholder()
        row  = conn.execute(
            f"SELECT * FROM users WHERE username = {p}", (username,)
        ).fetchone()
        conn.close()
        if not row:
            return None
        stored = row["password"] if isinstance(row, dict) else row["password"]
        if not bcrypt.checkpw(plain_password.encode(), stored.encode()):
            return None
        return cls(row["id"], row["username"], row["balance"])

    @classmethod
    def find(cls, user_id):
        conn = cls.db.connect()
        p    = cls.db.placeholder()
        row  = conn.execute(
            f"SELECT * FROM users WHERE id = {p}", (user_id,)
        ).fetchone()
        conn.close()
        if row:
            return cls(row["id"], row["username"], row["balance"])
        return None

    def make_token(self, secret):
        payload = {
            "user_id": self.id,
            "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }
        return jwt.encode(payload, secret, algorithm="HS256")

    @staticmethod
    def decode_token(token, secret):
        try:
            return jwt.decode(token, secret, algorithms=["HS256"])
        except Exception:
            return None

    def update_balance(self, new_balance):
        self.balance = round(new_balance, 2)
        conn = self.db.connect()
        p    = self.db.placeholder()
        conn.execute(
            f"UPDATE users SET balance = {p} WHERE id = {p}",
            (self.balance, self.id)
        )
        conn.commit()
        conn.close()

    def to_dict(self):
        return {"id": self.id, "username": self.username, "balance": self.balance}

    def __repr__(self):
        return f"<User {self.username} ${self.balance}>"
