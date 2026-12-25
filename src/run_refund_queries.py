
import pandas as pd
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

DB_PATH = BASE_DIR / "data" / "processed" / "zippto.db"
SQL_PATH = BASE_DIR / "sql" / "refund_questions.sql"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

conn = sqlite3.connect(DB_PATH)

print("Optimizing database...", flush=True)

conn.execute("""
    CREATE TEMP TABLE refund_summary AS
    SELECT
        SUBSTR(order_id, 1, LENGTH(order_id) - 2)
            AS original_order_id,
        SUM(ABS(gmv)) AS refund_amount
    FROM refunds
    WHERE SUBSTR(order_id, -2) = '-R'
    GROUP BY original_order_id
""")

conn.execute("""
    CREATE UNIQUE INDEX idx_refund_original_id
    ON refund_summary(original_order_id)
""")

print("Database optimization completed!", flush=True)

sql_text = SQL_PATH.read_text(encoding="utf-8")

queries = [
    q for q in sql_text.split(";")
    if q.strip()
]

assert len(queries) == 2

question_numbers = [2, 9]
report = []

for question, query in zip(question_numbers, queries):

    query = query[query.index("SELECT\n    o."):]

    query = query.replace(
        "LEFT JOIN refund_totals",
        "LEFT JOIN refund_summary"
    )

    print(f"\nRunning Question {question}...", flush=True)

    result = pd.read_sql_query(query, conn)

    output = (
        f"\nQUESTION {question}\n"
        + "-" * 60
        + "\n"
        + result.to_string(index=False)
    )

    print(output)
    report.append(output)

    result.to_csv(
        REPORT_DIR / f"question_{question}.csv",
        index=False
    )

conn.close()

(REPORT_DIR / "refund_sql_results.txt").write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\nREFUND SQL ANALYSIS COMPLETED!")
