
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"

df = pd.read_csv(PROCESSED_DIR / "orders_phase1.csv")

print("=" * 60)
print("ZIPPTO - DATA CLEANING PHASE 2")
print("=" * 60)

print("Rows Before Phase 2:", len(df))

# 1. Check duplicate records after standardisation
comparison_columns = [
    col for col in df.columns
    if col not in ["source_system", "created_at"]
]

before = len(df)

df = df.drop_duplicates(
    subset=comparison_columns
).copy()

print("Additional Duplicates Removed:",
      before - len(df))

print("Remaining Repeated Order IDs:",
      df["order_id"].duplicated().sum())

# Stop if unresolved duplicate IDs exist
assert not df["order_id"].duplicated().any(), \
    "Unresolved duplicate order IDs found"

# 2. Convert timestamp
df["created_at_ist"] = pd.to_datetime(
    df["created_at_ist"]
)

# 3. Separate order statuses
delivered = df[df["status"] == "DELIVERED"].copy()
refunds = df[df["status"] == "REFUNDED"].copy()
cancelled = df[df["status"] == "CANCELLED"].copy()

# 4. Check refund linkage
matched_refunds = refunds["order_id"].isin(
    delivered["order_id"]
)

print("\nRefund IDs Matching Delivered Orders:",
      matched_refunds.sum())

print("Unmatched Refund IDs:",
      (~matched_refunds).sum())

# 5. Calculate on-time delivery
delivered["on_time"] = (
    delivered["delivered_minutes"]
    <= delivered["promised_minutes"]
)

# 6. Create date and week columns
delivered["order_date"] = (
    delivered["created_at_ist"].dt.date
)

start_date = pd.Timestamp("2026-08-03")

delivered["week"] = (
    (delivered["created_at_ist"] - start_date)
    .dt.days // 7 + 1
)

# 7. Save cleaned datasets
delivered.to_csv(
    PROCESSED_DIR / "cleaned_orders.csv",
    index=False
)

refunds.to_csv(
    PROCESSED_DIR / "cleaned_refunds.csv",
    index=False
)

cancelled.to_csv(
    PROCESSED_DIR / "cleaned_cancelled.csv",
    index=False
)

df.to_csv(
    PROCESSED_DIR / "cleaned_transactions.csv",
    index=False
)

# 8. Final summary
print("\nFINAL DATA QUALITY SUMMARY")
print("-" * 60)

print("Total Cleaned Transactions:", len(df))
print("Delivered Orders:", len(delivered))
print("Refund Records:", len(refunds))
print("Cancelled Orders:", len(cancelled))

print("Duplicate Delivered IDs:",
      delivered["order_id"].duplicated().sum())

print("Missing Delivery Minutes:",
      delivered["delivered_minutes"].isna().sum())

print("\nDATA CLEANING PHASE 2 COMPLETED!")
