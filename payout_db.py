import sqlite3
from datetime import datetime


def init_db(db_name: str = "payouts.db") -> None:
    """Create the payouts table if it does not already exists."""
    with sqlite3.connect(db_name) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS payouts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT NOT NULL,
                usd_amount REAL NOT NULL,
                php_amount REAL NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def save_payout(platform: str, usd_amount: float, php_amount: float, db_name: str = "payouts.db") -> None:
    """Insert a new payout record safely using parameterized SQL (?)."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    with sqlite3.connect(db_name) as conn:
        conn.execute(
            "INSERT INTO payouts (platform, usd_amount, php_amount, created_at) VALUES (?, ?, ?, ?)",
            (platform, usd_amount, php_amount, timestamp),
        )


def get_all_payouts(db_name: str = "payouts.db") -> list[tuple]:
    """Fetch all saved payout records ordered from newest to oldest."""
    with sqlite3.connect(db_name) as conn:
        cursor = conn.execute(
            "SELECT id, platform, usd_amount, php_amount, created_at FROM payouts ORDER BY id DESC"
        )
        return cursor.fetchall()


if __name__ == "__main__":
    init_db()
    save_payout("Outlier AI", 25.00, 1450.00)
    print("Saved Payouts:", get_all_payouts())