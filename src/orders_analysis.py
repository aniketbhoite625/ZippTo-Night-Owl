
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "raw"

df = pd.read_csv(DATA_DIR / "orders.csv")

print("=" * 50)
print("ORDERS DATASET - DETAILED ANALYSIS")
print("=" * 50)

# Missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Duplicate order IDs
print("\nDuplicate Order IDs:")
print(df["order_id"].duplicated().sum())

# Order status
print("\nOrder Status Distribution:")
print(df["status"].value_counts(dropna=False))

# Test orders
print("\nTest Order Count:")
print(df["is_test"].value_counts(dropna=False))

# City distribution
print("\nCity Distribution:")
print(df["city"].value_counts(dropna=False))

# Timestamp samples
print("\nCreated At Samples:")
print(df["created_at"].head(10).to_string(index=False))

print("\nOrders Analysis Completed!")
