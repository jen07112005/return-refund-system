import csv
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CSV_FILE = PROJECT_ROOT / "data" / "returns.csv"
DATABASE_FILE = PROJECT_ROOT / "data" / "returns.db"


def load_csv_into_database():
    with CSV_FILE.open("r", newline="", encoding="utf-8") as csv_file:
        records = list(csv.DictReader(csv_file))

    with sqlite3.connect(DATABASE_FILE) as connection:
        # Rebuild the table so that schema changes take effect.
        connection.execute("DROP TABLE IF EXISTS returns")
        connection.execute("""
            CREATE TABLE returns (
                order_id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                account_age_days INTEGER NOT NULL,
                total_orders INTEGER NOT NULL,
                return_ratio REAL NOT NULL,
                item_category TEXT NOT NULL,
                delivery_to_return_days INTEGER NOT NULL,
                claim_amount REAL NOT NULL,
                return_reason TEXT NOT NULL,
                is_abuse INTEGER NOT NULL,
                is_holiday_sale INTEGER NOT NULL
            )
        """)

        connection.executemany("""
            INSERT INTO returns (
                order_id,
                customer_id,
                account_age_days,
                total_orders,
                return_ratio,
                item_category,
                delivery_to_return_days,
                claim_amount,
                return_reason,
                is_abuse,
                is_holiday_sale
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (
                row["order_id"],
                row["customer_id"],
                int(row["account_age_days"]),
                int(row["total_orders"]),
                float(row["return_ratio"]),
                row["item_category"],
                int(row["delivery_to_return_days"]),
                float(row["claim_amount"]),
                row["return_reason"],
                int(row["is_abuse"]),
                int(row["is_holiday_sale"]),
            )
            for row in records
        ])

    print(f"Loaded {len(records)} records into {DATABASE_FILE}")


def get_order_history(order_id):
    with sqlite3.connect(DATABASE_FILE) as connection:
        connection.row_factory = sqlite3.Row

        order_row = connection.execute(
            "SELECT * FROM returns WHERE order_id = ?",
            (order_id,),
        ).fetchone()

        if order_row is None:
            return None, []

        order = dict(order_row)

        history_rows = connection.execute(
            """
            SELECT * FROM returns
            WHERE customer_id = ? AND order_id != ?
            ORDER BY order_id
            """,
            (order["customer_id"], order_id),
        ).fetchall()

        history = [dict(row) for row in history_rows]

    # Calculated from the return history at request time.
    returns = len(history) + 1
    order["return_ratio"] = round(
        min(returns / max(order["total_orders"], 1), 1.0), 4
    )

    return order, history

if __name__ == "__main__":
    load_csv_into_database()