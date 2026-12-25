
import pandas as pd
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

conn = sqlite3.connect(
    BASE_DIR / "data" / "processed" / "zippto.db"
)

sql = (
    BASE_DIR / "sql" / "economics_questions.sql"
).read_text(encoding="utf-8")

queries = [
    q.strip()
    for q in sql.split(";")
    if q.strip()
]

assert len(queries) == 2

for number, query in zip([6, 7], queries):

    result = pd.read_sql_query(query, conn)

    print(f"\nQUESTION {number}")
    print(result.to_string(index=False))

    result.to_csv(
        BASE_DIR / "reports" /
        f"question_{number}_sql.csv",
        index=False
    )

conn.close()

print("\nECONOMICS SQL QUERIES COMPLETED!")

