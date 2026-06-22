"""
database.py — Database Class
=============================
Supports TWO database backends:
  - SQLite  : used locally on your Mac (no setup needed)
  - MySQL   : used on PythonAnywhere (persistent, online)

The app automatically picks the right one based on an
environment variable called DATABASE_URL.

If DATABASE_URL is set  → use MySQL (production/online)
If DATABASE_URL is not set → use SQLite (local development)

OOP concept: ENCAPSULATION
All database logic is in one place. User, Stock, Trade classes
never touch the database directly — they ask Database for a connection.
"""

import os
import sqlite3


class Database:
    def __init__(self):
        # Check if a MySQL URL has been provided via environment variable
        self.db_url = os.environ.get("DATABASE_URL", None)
        self.use_mysql = self.db_url is not None

    def connect(self):
        """
        Returns a database connection.
        Automatically picks MySQL or SQLite based on environment.
        """
        if self.use_mysql:
            return self._mysql_connect()
        else:
            return self._sqlite_connect()

    def _sqlite_connect(self):
        """Local SQLite connection — for development on your Mac."""
        conn = sqlite3.connect("tradelearn.db")
        conn.row_factory = sqlite3.Row  # allows row["column_name"] syntax
        return conn

    def _mysql_connect(self):
        """
        MySQL connection — for PythonAnywhere online deployment.
        Uses pymysql which mimics the sqlite3 interface so the
        rest of the code works identically for both databases.
        """
        import pymysql
        import pymysql.cursors
        from urllib.parse import urlparse

        url    = urlparse(self.db_url)
        conn   = pymysql.connect(
            host     = url.hostname,
            user     = url.username,
            password = url.password,
            database = url.path.lstrip("/"),
            cursorclass = pymysql.cursors.DictCursor,  # same as sqlite3.Row
            autocommit  = False
        )
        return conn

    def setup(self):
        """
        Creates all tables if they don't exist yet.
        Uses IF NOT EXISTS so it's safe to run every time the app starts.
        The SQL is slightly different for MySQL vs SQLite — we handle both.
        """
        conn = self.connect()

        if self.use_mysql:
            self._setup_mysql(conn)
        else:
            self._setup_sqlite(conn)

        conn.close()
        print("✅ Database ready (" + ("MySQL" if self.use_mysql else "SQLite") + ")")

    def _setup_sqlite(self, conn):
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                balance  REAL DEFAULT 10000.0
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS trades (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER NOT NULL,
                symbol      TEXT NOT NULL,
                action      TEXT NOT NULL,
                shares      REAL NOT NULL,
                price       REAL NOT NULL,
                stop_loss   REAL,
                take_profit REAL,
                status      TEXT DEFAULT 'OPEN',
                opened_at   TEXT DEFAULT (datetime('now')),
                closed_at   TEXT,
                pnl         REAL DEFAULT 0
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS quiz_scores (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id   INTEGER NOT NULL,
                score     INTEGER DEFAULT 0,
                played_at TEXT DEFAULT (datetime('now'))
            )
        """)
        conn.commit()

    def _setup_mysql(self, conn):
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id       INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(80) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                balance  FLOAT DEFAULT 10000.0
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS trades (
                id          INT AUTO_INCREMENT PRIMARY KEY,
                user_id     INT NOT NULL,
                symbol      VARCHAR(20) NOT NULL,
                action      VARCHAR(10) NOT NULL,
                shares      FLOAT NOT NULL,
                price       FLOAT NOT NULL,
                stop_loss   FLOAT,
                take_profit FLOAT,
                status      VARCHAR(10) DEFAULT 'OPEN',
                opened_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
                closed_at   DATETIME,
                pnl         FLOAT DEFAULT 0
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS quiz_scores (
                id        INT AUTO_INCREMENT PRIMARY KEY,
                user_id   INT NOT NULL,
                score     INT DEFAULT 0,
                played_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()

    def placeholder(self):
        """
        Returns the correct SQL placeholder character.
        SQLite uses ?  e.g. WHERE id = ?
        MySQL  uses %s e.g. WHERE id = %s
        """
        return "%s" if self.use_mysql else "?"
