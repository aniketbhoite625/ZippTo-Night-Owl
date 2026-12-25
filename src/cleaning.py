
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW_DIR / "orders.csv")

print("=" * 60)
print("ZIPPTO - DATA CLEANING PHASE 1")
print("=" * 60)

print("Original Rows:", len(df))

# 1. Count raw UTC timestamps
utc_mask = df["created_at"].str.strip().str.endswith("Z")

print("Raw UTC Rows:", utc_mask.sum())

# 2. Remove exact duplicate rows
before = len(df)

df = df.drop_duplicates().copy()

print("Exact Duplicates Removed:", before - len(df))

# 3. Standardise city names
city_mapping = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

original_city = df["city"].copy()

df["city"] = (
    df["city"].str.strip().str.lower().map(city_mapping)
)

print("City Names Corrected:",
      (original_city != df["city"]).sum())

print("Unknown Cities:", df["city"].isna().sum())

# 4. Convert timestamps to IST
timestamps = df["created_at"].str.strip()
utc_mask = timestamps.str.endswith("Z")

ist_time = pd.Series(
    pd.NaT, index=df.index, dtype="datetime64[ns]"
)

ist_time.loc[utc_mask] = (
    pd.to_datetime(timestamps[utc_mask], utc=True)
    .dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)

ist_time.loc[~utc_mask] = pd.to_datetime(
    timestamps[~utc_mask],
    format="%Y-%m-%d %H:%M:%S"
)

df["created_at_ist"] = ist_time

print("Invalid Timestamps:",
      df["created_at_ist"].isna().sum())

# 5. Remove test orders
before = len(df)

df = df[df["is_test"] == False].copy()

print("Test Rows Removed:", before - len(df))

# 6. Create hour column
df["hour"] = df["created_at_ist"].dt.hour

# 7. Classify Night and Day
df["hour_band"] = "Day"

df.loc[df["hour"] < 4, "hour_band"] = "Night"

# 8. Identify orders since launch
launch_date = pd.Timestamp("2026-09-28")

df["since_launch"] = (
    df["created_at_ist"] >= launch_date
)

# 9. Check remaining duplicate IDs
print("Remaining Repeated Order IDs:",
      df["order_id"].duplicated().sum())

print("\nCity Distribution:")
print(df["city"].value_counts())

print("\nOrder Status Distribution:")
print(df["status"].value_counts())

print("\nNight and Day Distribution:")
print(df["hour_band"].value_counts())

# 10. Save intermediate cleaned data
output_file = PROCESSED_DIR / "orders_phase1.csv"

df.to_csv(output_file, index=False)

print("\nRows After Phase 1:", len(df))
print("File Saved:", output_file)

print("\nDATA CLEANING PHASE 1 COMPLETED!")
