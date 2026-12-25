
import pandas as pd
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

DB_PATH = (
    BASE_DIR / "data" / "processed" / "zippto.db"
)

SQL_PATH = (
    BASE_DIR / "sql" / "experiment_questions.sql"
)

REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(exist_ok=True)

conn = sqlite3.connect(DB_PATH)

print("=" * 60)
print("ZIPPTO - EXPERIMENT ANALYSIS")
print("=" * 60)

# Verify experiment assignment

assignment = pd.read_sql_query(
    "SELECT * FROM experiment_assignment",
    conn
)

print("\nTotal Assigned Users:", len(assignment))

print("\nDuplicate Customer Assignments:",
      assignment["customer_id"].duplicated().sum())

print("\nMissing Experiment Groups:",
      assignment["experiment_group"].isna().sum())

print("\nExperiment Group Distribution:")
print(assignment["experiment_group"].value_counts())

print("\nAssignment Dates:")
print(assignment["assigned_at"].value_counts())

assert assignment["customer_id"].is_unique

assert assignment["experiment_group"].notna().all()

assert set(assignment["experiment_group"]) == {
    "control", "free_delivery"
}

# Verify night order assignment coverage

unassigned = pd.read_sql_query("""
    SELECT COUNT(*) AS unassigned_night_orders
    FROM orders o
    LEFT JOIN experiment_assignment e
        ON o.customer_id = e.customer_id
    WHERE o.since_launch = 1
      AND o.hour_band = 'Night'
      AND e.customer_id IS NULL
""", conn)

print("\nUnassigned Night Orders:")
print(unassigned.to_string(index=False))

assert unassigned.iloc[0, 0] == 0

# Execute Q12

print("\nRunning Question 12...", flush=True)

query = SQL_PATH.read_text(encoding="utf-8")

result = pd.read_sql_query(query, conn)

print("\nQUESTION 12 - FREE DELIVERY EXPERIMENT")
print("-" * 60)
print(result.to_string(index=False))

result.to_csv(
    REPORT_DIR / "question_12.csv",
    index=False
)

(REPORT_DIR / "experiment_sql_results.txt").write_text(
    result.to_string(index=False),
    encoding="utf-8"
)

conn.close()

print("\nEXPERIMENT SQL ANALYSIS COMPLETED!")

