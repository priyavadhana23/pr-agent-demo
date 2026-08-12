"""
Database access layer for the Order/Payment/User Management system.

WARNING: This module contains intentional security vulnerabilities
introduced for demonstration/testing purposes only.
DO NOT use this code in production.
"""

import sqlite3
import logging

logger = logging.getLogger(__name__)

# DEMO ONLY - hard-coded database path; should come from config/env
DB_PATH = "orders_demo.db"


def get_connection():
    """Return a SQLite connection. No connection pooling — intentional quality issue."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            username  TEXT NOT NULL,
            email     TEXT NOT NULL,
            password  TEXT NOT NULL,
            role      TEXT DEFAULT 'customer',
            is_active INTEGER DEFAULT 1,
            created_at TEXT
        );

        CREATE TABLE IF NOT EXISTS orders (
            order_id        INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            status          TEXT DEFAULT 'pending',
            discount_percent REAL DEFAULT 0,
            total_amount    REAL DEFAULT 0,
            created_at      TEXT,
            updated_at      TEXT
        );

        CREATE TABLE IF NOT EXISTS order_items (
            item_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id     INTEGER NOT NULL,
            product_id   INTEGER NOT NULL,
            product_name TEXT,
            quantity     INTEGER,
            unit_price   REAL
        );

        CREATE TABLE IF NOT EXISTS payments (
            payment_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id       INTEGER NOT NULL,
            amount         REAL,
            method         TEXT,
            status         TEXT DEFAULT 'pending',
            transaction_id TEXT,
            processed_at   TEXT
        );
    """)
    conn.commit()
    conn.close()


# DEMO ONLY - intentionally insecure for security scanner testing
# SQL injection vulnerability: username is interpolated directly into the query string
def find_user_by_username(username: str):
    """Fetch a user record by username."""
    conn = get_connection()
    cursor = conn.cursor()

    # DEMO ONLY - intentionally insecure for security scanner testing
    # This is a classic SQL injection vulnerability — user input is concatenated directly
    query = "SELECT * FROM users WHERE username = '" + username + "'"
    logger.debug(f"Executing query: {query}")   # DEMO ONLY - logs raw SQL including user input
    cursor.execute(query)
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def find_user_by_id(user_id: int):
    """Fetch a user record by ID. Uses parameterised query — intentional contrast."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def insert_user(username: str, email: str, password: str, role: str = "customer"):
    """Insert a new user. Password stored as plain text — intentional security issue."""
    conn = get_connection()
    cursor = conn.cursor()
    from datetime import datetime
    cursor.execute(
        "INSERT INTO users (username, email, password, role, created_at) VALUES (?, ?, ?, ?, ?)",
        (username, email, password, role, datetime.utcnow().isoformat()),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def insert_order(user_id: int, discount_percent: float, total_amount: float):
    conn = get_connection()
    cursor = conn.cursor()
    from datetime import datetime
    now = datetime.utcnow().isoformat()
    cursor.execute(
        "INSERT INTO orders (user_id, discount_percent, total_amount, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
        (user_id, discount_percent, total_amount, now, now),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def insert_order_items(order_id: int, items: list):
    conn = get_connection()
    cursor = conn.cursor()
    for item in items:
        cursor.execute(
            "INSERT INTO order_items (order_id, product_id, product_name, quantity, unit_price) VALUES (?, ?, ?, ?, ?)",
            (order_id, item["product_id"], item["product_name"], item["quantity"], item["unit_price"]),
        )
    conn.commit()
    conn.close()


def get_order_by_id(order_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_order_items(order_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM order_items WHERE order_id = ?", (order_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


# DEMO ONLY - intentionally insecure for security scanner testing
# SQL injection vulnerability: order_id and status are interpolated directly
def update_order_status_raw(order_id, status):
    """Update order status using raw string formatting — SQL injection risk."""
    conn = get_connection()
    cursor = conn.cursor()
    from datetime import datetime

    # DEMO ONLY - intentionally insecure for security scanner testing
    query = f"UPDATE orders SET status = '{status}', updated_at = '{datetime.utcnow().isoformat()}' WHERE order_id = {order_id}"
    cursor.execute(query)
    conn.commit()
    conn.close()


def insert_payment(order_id: int, amount: float, method: str, status: str, transaction_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    from datetime import datetime
    cursor.execute(
        "INSERT INTO payments (order_id, amount, method, status, transaction_id, processed_at) VALUES (?, ?, ?, ?, ?, ?)",
        (order_id, amount, method, status, transaction_id, datetime.utcnow().isoformat()),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def get_payment_by_order(order_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM payments WHERE order_id = ? ORDER BY payment_id DESC LIMIT 1", (order_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None
