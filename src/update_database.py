
import pandas as pd
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "processed"

conn = sqlite3.connect(DATA_DIR / "zippto.db")

tables = {
    "final_orders_economics":
        "final_orders_economics.csv",

    "store_nights":
        "store_nights.csv"
}

for table, filename in tables.items():

    df = pd.read_csv(DATA_DIR / filename)

    df.to_sql(
        table,
        conn,
        if_exists="replace",
        index=False
    )

    print(f"{table}: {len(df)} rows imported")

conn.execute("""
CREATE INDEX IF NOT EXISTS idx_economics_city_band
ON final_orders_economics(city, hour_band)
""")

conn.commit()
conn.close()

print("\nDATABASE UPDATED SUCCESSFULLY!")
