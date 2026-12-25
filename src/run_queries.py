
import pandas as pd
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

DB_PATH = BASE_DIR / "data" / "processed" / "zippto.db"
SQL_PATH = BASE_DIR / "sql" / "business_questions.sql"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

conn = sqlite3.connect(DB_PATH)

sql_text = SQL_PATH.read_text(encoding="utf-8")
queries = [q for q in sql_text.split(";") if q.strip()]

question_numbers = [1, 3, 4, 5, 8]
report = []

print("=" * 60)
print("ZIPPTO - BUSINESS QUESTIONS")
print("=" * 60)

for question, query in zip(question_numbers, queries):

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

(REPORT_DIR / "sql_results.txt").write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\nSQL ANALYSIS COMPLETED!")
print("Results saved in reports folder.")
