
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"

orders = pd.read_csv(
    DATA_DIR / "cleaned_orders.csv"
)

assignment = pd.read_csv(
    RAW_DIR / "experiment_assignment.csv"
)

launch_date = pd.Timestamp("2026-09-28")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

# Filter night orders since launch

night = orders[
    (orders["since_launch"] == 1)
    & (orders["hour_band"] == "Night")
].copy()

# Calculate experiment week

night["experiment_week"] = (
    (
        night["created_at_ist"] - launch_date
    ).dt.days // 7
) + 1

# Join experiment groups

night = night.merge(
    assignment[
        ["customer_id", "experiment_group"]
    ],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

assert night["experiment_group"].notna().all()
assert len(night) == 29343

# Assigned users per group

group_sizes = (
    assignment["experiment_group"]
    .value_counts()
)

# Weekly experiment metrics

weekly = night.groupby(
    ["experiment_week", "experiment_group"]
).agg(
    total_orders=("order_id", "count"),
    active_users=("customer_id", "nunique"),
    total_gmv=("gmv", "sum"),
    average_order_value=("gmv", "mean"),
    average_delivery_fee=("delivery_fee", "mean")
).reset_index()

weekly["assigned_users"] = (
    weekly["experiment_group"].map(group_sizes)
)

weekly["orders_per_user"] = (
    weekly["total_orders"]
    / weekly["assigned_users"]
)

weekly["conversion_rate_pct"] = (
    100 * weekly["active_users"]
    / weekly["assigned_users"]
)

# Compare weekly lift

comparison = weekly.pivot(
    index="experiment_week",
    columns="experiment_group",
    values="orders_per_user"
)

comparison["lift_pct"] = (
    (
        comparison["free_delivery"]
        / comparison["control"]
    ) - 1
) * 100

# Compare first and last four weeks

early = night[
    night["experiment_week"].between(1, 4)
]

late = night[
    night["experiment_week"].between(5, 8)
]

def calculate_lift(data):

    counts = (
        data.groupby("experiment_group")
        .size()
        .reindex(group_sizes.index, fill_value=0)
    )

    rates = counts / group_sizes

    return (
        rates["free_delivery"]
        / rates["control"] - 1
    ) * 100

early_lift = calculate_lift(early)
late_lift = calculate_lift(late)

print("=" * 60)
print("ZIPPTO - WEEKLY EXPERIMENT ANALYSIS")
print("=" * 60)

print("\nWEEKLY GROUP METRICS")
print(weekly.round(4).to_string(index=False))

print("\nWEEKLY ORDERS PER USER AND LIFT")
print(comparison.round(4).to_string())

print("\nNOVELTY EFFECT ANALYSIS")

print(
    "First 4 Weeks Lift %:",
    round(early_lift, 2)
)

print(
    "Last 4 Weeks Lift %:",
    round(late_lift, 2)
)

print(
    "Change in Lift (percentage points):",
    round(late_lift - early_lift, 2)
)

# Save reports

weekly.to_csv(
    REPORT_DIR / "experiment_weekly_metrics.csv",
    index=False
)

comparison.to_csv(
    REPORT_DIR / "experiment_weekly_lift.csv"
)

pd.DataFrame({
    "period": ["First 4 weeks", "Last 4 weeks"],
    "lift_pct": [early_lift, late_lift]
}).to_csv(
    REPORT_DIR / "experiment_novelty_effect.csv",
    index=False
)

print("\nWEEKLY EXPERIMENT ANALYSIS COMPLETED!")
