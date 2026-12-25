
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
print("ZIPPTO - REFUND LINKAGE VERIFICATION")
print("=" * 60)

# Remove -R suffix from refund order IDs
refunds["original_order_id"] = (
    refunds["order_id"]
    .str.replace(r"-R$", "", regex=True)
)

# Match refunds with delivered orders
linked = refunds.merge(
    orders[
        [
            "order_id",
            "customer_id",
            "city",
            "hour_band",
            "gmv",
            "since_launch"
        ]
    ],
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_order"),
    indicator=True,
    validate="many_to_one"
)

matched = linked[linked["_merge"] == "both"]
unmatched = linked[linked["_merge"] == "left_only"]

print("\nTotal Refund Records:", len(refunds))
print("Matched Refund Records:", len(matched))
print("Unmatched Refund Records:", len(unmatched))

print("\nMatching Percentage:")
print(round(len(matched) / len(refunds) * 100, 2))

print("\nCustomer ID Mismatches:")
print(
    (matched["customer_id_refund"]
     != matched["customer_id_order"]).sum()
)

print("\nCity Mismatches:")
print(
    (matched["city_refund"]
     != matched["city_order"]).sum()
)

print("\nHour Band Mismatches:")
print(
    (matched["hour_band_refund"]
     != matched["hour_band_order"]).sum()
)

print("\nLaunch Period Mismatches:")
print(
    (matched["since_launch_refund"]
     != matched["since_launch_order"]).sum()
)

print("\nRefund Amount Greater Than Original GMV:")
print(
    (matched["gmv_refund"].abs()
     > matched["gmv_order"]).sum()
)

print("\nSample Matched Records:")
print(
    matched[
        [
            "order_id_refund",
            "original_order_id",
            "gmv_refund",
            "gmv_order"
        ]
    ].head(10).to_string(index=False)
)

print("\nSample Unmatched Records:")
print(
    unmatched[
        ["order_id_refund", "original_order_id"]
    ].head(10).to_string(index=False)
)

linked.to_csv(
    DATA_DIR / "refunds_linked.csv",
    index=False
)

print("\nREFUND LINKAGE VERIFICATION COMPLETED!")
