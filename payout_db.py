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


def get_payout_summary(db_name: str = "payouts.db") -> dict:
    with sqlite3.connect(db_name) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*), COALESCE(SUM(usd_amount), 0.0), COALESCE(SUM(php_amount), 0.0) FROM payouts")
        row = cursor.fetchone()
        return {
            "total_count": row[0],
            "total_usd": round(row[1], 2),
            "total_php": round(row[2], 2),
        }


def delete_payout(payout_id: int, db_name: str = "payouts.db") -> bool:
    with sqlite3.connect(db_name) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM payouts WHERE id = ?", (payout_id,))
        conn.commit()
        return cursor.rowcount > 0


def update_payout(
        payout_id: int,
        platform: str,
        usd_amount: float,
        php_amount: float,
        db_name: str = "payouts.db",
) -> bool:
    with sqlite3.connect(db_name) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE payouts SET platform = ?, usd_amount = ?, php_amount = ? WHERE id =?",
            (platform, usd_amount, php_amount, payout_id),
        )
        conn.commit()
        return cursor.rowcount > 0


if __name__ == "__main__":
    init_db()
    save_payout("Outlier AI", 25.00, 1450.00)
    print("Saved Payouts:", get_all_payouts())