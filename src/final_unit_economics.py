
import pandas as pd
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"

orders = pd.read_csv(
    DATA_DIR / "orders_economics.csv"
)

store_nights = pd.read_csv(
    DATA_DIR / "store_nights.csv"
)

assignment = pd.read_csv(
    RAW_DIR / "experiment_assignment.csv"
)

print("=" * 60)
print("ZIPPTO - FINAL UNIT ECONOMICS")
print("=" * 60)

# 1. Calculate store cost per night order

store_nights["store_cost_per_order"] = (
    store_nights["store_cost"]
    / store_nights["night_orders"].replace(0, np.nan)
)

zero_order_nights = store_nights[
    store_nights["night_orders"] == 0
].copy()

allocation = store_nights[
    [
        "store_id",
        "order_date",
        "store_cost_per_order"
    ]
]

# 2. Merge store-night costs

orders = orders.merge(
    allocation,
    on=["store_id", "order_date"],
    how="left",
    validate="many_to_one"
)

night_mask = orders["hour_band"] == "Night"

assert orders.loc[
    night_mask, "store_cost_per_order"
].notna().all()

# Store costs apply only to night orders

orders["store_cost_per_order"] = np.where(
    night_mask,
    orders["store_cost_per_order"],
    0
)

# 3. Final contribution margin

orders["contribution_margin"] = (
    orders["margin_before_store_cost"]
    - orders["store_cost_per_order"]
)

# 4. Validate fixed cost allocation

total_fixed_cost = store_nights["store_cost"].sum()

allocated_cost = orders[
    "store_cost_per_order"
].sum()

unallocated_cost = zero_order_nights[
    "store_cost"
].sum()

assert np.isclose(
    allocated_cost + unallocated_cost,
    total_fixed_cost
)

print("\n1. COST RECONCILIATION")

print("Total Orders:", len(orders))
print("Night Orders:", night_mask.sum())
print("Total Store Nights:", len(store_nights))
print("Zero Order Nights:", len(zero_order_nights))

print("Total Fixed Cost:",
      round(total_fixed_cost, 2))

print("Allocated Cost:",
      round(allocated_cost, 2))

print("Unallocated Cost:",
      round(unallocated_cost, 2))

# 5. Reusable summary function

def summarize(data, group_columns):

    result = data.groupby(
        group_columns
    ).agg(
        total_orders=("order_id", "count"),
        gross_gmv=("gmv", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost_per_order", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        store_cost=("store_cost_per_order", "sum"),
        contribution_margin=(
            "contribution_margin", "sum"
        )
    ).reset_index()

    return result

# 6. Day vs Night economics

hour_summary = summarize(
    orders, ["hour_band"]
)

# Include fixed costs from zero-order nights

hour_summary.loc[
    hour_summary["hour_band"] == "Night",
    "store_cost"
] += unallocated_cost

hour_summary.loc[
    hour_summary["hour_band"] == "Night",
    "contribution_margin"
] -= unallocated_cost

hour_summary["margin_per_order"] = (
    hour_summary["contribution_margin"]
    / hour_summary["total_orders"]
)

hour_summary["aov"] = (
    hour_summary["gross_gmv"]
    / hour_summary["total_orders"]
)

print("\n2. DAY VS NIGHT UNIT ECONOMICS")
print(hour_summary.round(2).to_string(index=False))

# 7. City and hour-band economics

city_summary = summarize(
    orders, ["city", "hour_band"]
)

zero_cost_by_city = (
    zero_order_nights.groupby("city")["store_cost"]
    .sum()
)

for city, cost in zero_cost_by_city.items():

    mask = (
        (city_summary["city"] == city)
        & (city_summary["hour_band"] == "Night")
    )

    if not mask.any():
        city_summary = pd.concat([
            city_summary,
            pd.DataFrame([{
                "city": city,
                "hour_band": "Night",
                "total_orders": 0,
                "gross_gmv": 0,
                "net_revenue": 0,
                "rider_cost": 0,
                "packaging_cost": 0,
                "store_cost": 0,
                "contribution_margin": 0
            }])
        ], ignore_index=True)

        mask = (
            (city_summary["city"] == city)
            & (city_summary["hour_band"] == "Night")
        )

    city_summary.loc[mask, "store_cost"] += cost

    city_summary.loc[
        mask, "contribution_margin"
    ] -= cost

city_summary["margin_per_order"] = (
    city_summary["contribution_margin"]
    / city_summary["total_orders"].replace(0, np.nan)
)

print("\n3. CITY AND HOUR BAND ECONOMICS")

print(
    city_summary.round(2).to_string(index=False)
)

# 8. Night city profitability ranking

night_cities = city_summary[
    city_summary["hour_band"] == "Night"
].sort_values("margin_per_order")

print("\n4. NIGHT CITY PROFITABILITY RANKING")

print(
    night_cities.round(2).to_string(index=False)
)

# 9. Final experiment group allocation

orders = orders.merge(
    assignment[
        ["customer_id", "experiment_group"]
    ],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

night = orders[
    orders["hour_band"] == "Night"
]

assert night["experiment_group"].notna().all()

experiment_summary = summarize(
    night, ["experiment_group"]
)

experiment_summary["margin_per_order"] = (
    experiment_summary["contribution_margin"]
    / experiment_summary["total_orders"]
)

group_sizes = (
    assignment["experiment_group"].value_counts()
)

experiment_summary["assigned_users"] = (
    experiment_summary["experiment_group"]
    .map(group_sizes)
)

experiment_summary["margin_per_assigned_user"] = (
    experiment_summary["contribution_margin"]
    / experiment_summary["assigned_users"]
)

print("\n5. FINAL EXPERIMENT PROFITABILITY")

print(
    experiment_summary.round(2)
    .to_string(index=False)
)

# 10. Final reconciliation checks

assert len(orders) == 173726
assert len(night) == 29343

assert np.isclose(
    city_summary["contribution_margin"].sum(),
    hour_summary["contribution_margin"].sum()
)

assert np.isclose(
    city_summary["store_cost"].sum(),
    total_fixed_cost
)

# 11. Save final datasets and reports

orders.to_csv(
    DATA_DIR / "final_orders_economics.csv",
    index=False
)

hour_summary.to_csv(
    REPORT_DIR / "final_unit_economics.csv",
    index=False
)

city_summary.to_csv(
    REPORT_DIR / "final_city_economics.csv",
    index=False
)

experiment_summary.to_csv(
    REPORT_DIR / "final_experiment_profitability.csv",
    index=False
)

hour_summary.to_csv(
    REPORT_DIR / "question_6.csv",
    index=False
)

night_cities.to_csv(
    REPORT_DIR / "question_7.csv",
    index=False
)

print("\nALL RECONCILIATION CHECKS PASSED!")
print("FINAL UNIT ECONOMICS COMPLETED!")
