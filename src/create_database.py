
import pandas as pd
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

# Create SQLite database
db_path = PROCESSED_DIR / "zippto.db"

conn = sqlite3.connect(db_path)

tables = {
    "orders": PROCESSED_DIR / "cleaned_orders.csv",
    "refunds": PROCESSED_DIR / "cleaned_refunds.csv",
    "cancelled": PROCESSED_DIR / "cleaned_cancelled.csv",
    "transactions": PROCESSED_DIR / "cleaned_transactions.csv",
    "customers": RAW_DIR / "customers.csv",
    "stores": RAW_DIR / "stores.csv",
    "riders": RAW_DIR / "riders.csv",
    "experiment_assignment": RAW_DIR / "experiment_assignment.csv",
    "cost_rider_by_hour": RAW_DIR / "cost_rider_by_hour.csv"
}

print("=" * 60)
print("ZIPPTO - DATABASE CREATION")
print("=" * 60)

for table_name, file_path in tables.items():

    df = pd.read_csv(file_path)

    df.to_sql(
        table_name,
        conn,
        if_exists="replace",
        index=False
    )

    print(f"{table_name}: {len(df)} rows imported")

# Verify delivered order count
query = "SELECT COUNT(*) AS total_delivered_orders FROM orders"

result = pd.read_sql_query(query, conn)

print("\nQUESTION 1 ANSWER:")
print(result.to_string(index=False))

conn.close()

print("\nDATABASE CREATED SUCCESSFULLY!")
print("Database Location:", db_path)
