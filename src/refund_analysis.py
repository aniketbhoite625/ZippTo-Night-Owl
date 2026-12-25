
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data" / "processed"

orders = pd.read_csv(
    DATA_DIR / "cleaned_orders.csv"
)

refunds = pd.read_csv(
    DATA_DIR / "cleaned_refunds.csv"
)

print("=" * 60)
print("ZIPPTO - REFUND INSPECTION")
print("=" * 60)

print("\nRefund Records:", len(refunds))

print("\nRefund Columns:")
print(refunds.columns.tolist())

print("\nRefund GMV Statistics:")
print(refunds["gmv"].describe())

print("\nNegative GMV Rows:")
print((refunds["gmv"] < 0).sum())

print("\nPositive GMV Rows:")
print((refunds["gmv"] > 0).sum())

print("\nTotal Refund GMV:")
print(refunds["gmv"].sum())

print("\nRefund Status:")
print(refunds["status"].value_counts())

print("\nRefunds Since Launch:")
launch_refunds = refunds[
    refunds["since_launch"] == 1
]

print(len(launch_refunds))

print("\nRefund GMV by Hour Band:")
print(
    launch_refunds.groupby("hour_band")["gmv"]
    .agg(["count", "sum"])
)

print("\nRefund GMV by City:")
print(
    launch_refunds.groupby("city")["gmv"]
    .agg(["count", "sum"])
)

print("\nSample Refund Records:")
print(refunds.head(5).to_string(index=False))

print("\nMatching Delivered Order IDs:")
print(
    refunds["order_id"]
    .isin(orders["order_id"])
    .sum()
)

print("\nREFUND INSPECTION COMPLETED!")
