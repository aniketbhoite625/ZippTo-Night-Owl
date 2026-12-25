
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"

raw = pd.read_csv(RAW_DIR / "orders.csv")

phase1 = pd.read_csv(
    DATA_DIR / "orders_phase1.csv"
)

cleaned = pd.read_csv(
    DATA_DIR / "cleaned_transactions.csv"
)

delivered = pd.read_csv(
    DATA_DIR / "cleaned_orders.csv"
)

refunds = pd.read_csv(
    DATA_DIR / "cleaned_refunds.csv"
)

cancelled = pd.read_csv(
    DATA_DIR / "cleaned_cancelled.csv"
)

print("=" * 60)
print("ZIPPTO - FINAL DATA QUALITY AUDIT")
print("=" * 60)

# 1. Raw data issues

raw_rows = len(raw)

raw_duplicate_ids = (
    raw["order_id"].duplicated().sum()
)

exact_duplicates = raw.duplicated().sum()

raw_test_mask = (
    raw["is_test"].astype(str)
    .str.strip().str.lower()
    .isin(["true", "1"])
)

raw_test_orders = raw_test_mask.sum()

utc_count = (
    raw["created_at"].astype(str)
    .str.endswith("Z").sum()
)

print("\n1. RAW DATA QUALITY")

print("Raw Rows:", raw_rows)
print("Repeated Order IDs:", raw_duplicate_ids)
print("Exact Duplicate Rows:", exact_duplicates)
print("Raw Test Rows:", raw_test_orders)
print("Raw UTC Timestamps:", utc_count)

# 2. Actual cleaning sequence

after_exact = raw.drop_duplicates()

test_mask = (
    after_exact["is_test"].astype(str)
    .str.strip().str.lower()
    .isin(["true", "1"])
)

test_removed = test_mask.sum()

after_tests = after_exact.loc[~test_mask]

remaining_duplicate_ids = (
    after_tests["order_id"].duplicated().sum()
)

phase2_removed = len(phase1) - len(cleaned)

total_duplicates_removed = (
    exact_duplicates + phase2_removed
)

duplicate_test_overlap = (
    raw_duplicate_ids - total_duplicates_removed
)

print("\n2. CLEANING RECONCILIATION")

print("Exact Duplicates Removed:",
      exact_duplicates)

print("Test Rows Removed:",
      test_removed)

print("Remaining Repeated IDs:",
      remaining_duplicate_ids)

print("Phase 2 Duplicates Removed:",
      phase2_removed)

print("Total Duplicate Rows Removed:",
      total_duplicates_removed)

print("Duplicate Count Difference:",
      duplicate_test_overlap)

# 3. Final cleaned dataset

print("\n3. FINAL DATASET")

print("Cleaned Transactions:", len(cleaned))
print("Delivered Orders:", len(delivered))
print("Refund Records:", len(refunds))
print("Cancelled Orders:", len(cancelled))

print("Remaining Duplicate IDs:",
      cleaned["order_id"].duplicated().sum())

print("Missing IST Timestamps:",
      cleaned["created_at_ist"].isna().sum())

print("Missing Delivered Minutes:",
      delivered["delivered_minutes"].isna().sum())

print("Negative Refund Rows:",
      (refunds["gmv"] < 0).sum())

print("\nFinal City Names:")

print(
    cleaned["city"].value_counts().to_string()
)

# 4. Validate reconciliation

assert (
    raw_rows
    - exact_duplicates
    - test_removed
    - phase2_removed
    == len(cleaned)
)

assert len(after_tests) == len(phase1)

assert remaining_duplicate_ids == phase2_removed

assert (
    len(delivered)
    + len(refunds)
    + len(cancelled)
    == len(cleaned)
)

assert cleaned["order_id"].is_unique

assert cleaned["created_at_ist"].notna().all()

# 5. Save audit report

audit = pd.DataFrame([
    ["Raw rows", raw_rows],
    ["Raw repeated order IDs", raw_duplicate_ids],
    ["Exact duplicates removed", exact_duplicates],
    ["Test rows removed", test_removed],
    ["Phase 2 duplicates removed", phase2_removed],
    ["Total duplicates removed", total_duplicates_removed],
    ["Duplicate count difference", duplicate_test_overlap],
    ["Raw UTC timestamps", utc_count],
    ["Cleaned transactions", len(cleaned)],
    ["Delivered orders", len(delivered)],
    ["Refund records", len(refunds)],
    ["Cancelled orders", len(cancelled)],
    ["Remaining duplicate IDs", 0]
], columns=["metric", "count"])

audit.to_csv(
    REPORT_DIR / "final_data_quality_audit.csv",
    index=False
)

pd.DataFrame([{
    "duplicate_rows_removed": total_duplicates_removed,
    "raw_repeated_order_ids": raw_duplicate_ids
}]).to_csv(
    REPORT_DIR / "question_10.csv",
    index=False
)

pd.DataFrame([{
    "raw_utc_timestamps": utc_count
}]).to_csv(
    REPORT_DIR / "question_11.csv",
    index=False
)

print("\nALL AUDIT CHECKS PASSED!")
print("FINAL DATA QUALITY AUDIT COMPLETED!")

