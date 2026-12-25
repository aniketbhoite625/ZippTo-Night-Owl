
import pandas as pd
import numpy as np
import json
from scipy import stats
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"

orders = pd.read_csv(
    DATA_DIR / "orders_economics.csv"
)

assignment = pd.read_csv(
    RAW_DIR / "experiment_assignment.csv"
)

store_nights = pd.read_csv(
    DATA_DIR / "store_nights.csv"
)

# Filter night orders

night = orders[
    orders["hour_band"] == "Night"
].copy()

night = night.merge(
    assignment[
        ["customer_id", "experiment_group"]
    ],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

assert len(night) == 29343
assert night["experiment_group"].notna().all()

# Group-level profitability

summary = night.groupby(
    "experiment_group"
).agg(
    total_orders=("order_id", "count"),
    total_gmv=("gmv", "sum"),
    total_delivery_fee=("delivery_fee", "sum"),
    net_revenue=("net_revenue", "sum"),
    rider_cost=("rider_cost_per_order", "sum"),
    packaging_cost=("packaging_cost", "sum"),
    variable_margin=(
        "margin_before_store_cost", "sum"
    )
)

group_sizes = (
    assignment["experiment_group"]
    .value_counts()
)

summary["assigned_users"] = group_sizes

# Allocate shared fixed store costs
# proportionally to each group's order volume

total_store_cost = (
    store_nights["store_cost"].sum()
)

summary["allocated_store_cost"] = (
    total_store_cost
    * summary["total_orders"]
    / summary["total_orders"].sum()
)

summary["contribution_margin"] = (
    summary["variable_margin"]
    - summary["allocated_store_cost"]
)

summary["margin_per_order"] = (
    summary["contribution_margin"]
    / summary["total_orders"]
)

summary["margin_per_assigned_user"] = (
    summary["contribution_margin"]
    / summary["assigned_users"]
)

summary["variable_margin_per_user"] = (
    summary["variable_margin"]
    / summary["assigned_users"]
)

summary["average_order_value"] = (
    summary["total_gmv"]
    / summary["total_orders"]
)

print("=" * 60)
print("ZIPPTO - EXPERIMENT PROFITABILITY")
print("=" * 60)

print("\nGROUP PROFITABILITY")
print(summary.round(2).T.to_string())

print("\nTotal Allocated Store Cost:")
print(summary["allocated_store_cost"].sum())

# Customer-level metrics

customer_metrics = night.groupby(
    "customer_id"
).agg(
    orders=("order_id", "count"),
    gmv=("gmv", "sum"),
    variable_margin=(
        "margin_before_store_cost", "sum"
    )
).reset_index()

users = assignment.merge(
    customer_metrics,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

users[
    ["orders", "gmv", "variable_margin"]
] = users[
    ["orders", "gmv", "variable_margin"]
].fillna(0)

control = users[
    users["experiment_group"] == "control"
]

treatment = users[
    users["experiment_group"] == "free_delivery"
]

# Statistical test for variable margin per user

test = stats.ttest_ind(
    treatment["variable_margin"],
    control["variable_margin"],
    equal_var=False
)

ci = test.confidence_interval(
    confidence_level=0.95
)

margin_difference = (
    treatment["variable_margin"].mean()
    - control["variable_margin"].mean()
)

print("\nVARIABLE MARGIN SIGNIFICANCE")

print("Control Mean:",
      round(control["variable_margin"].mean(), 4))

print("Treatment Mean:",
      round(treatment["variable_margin"].mean(), 4))

print("Difference:", round(margin_difference, 4))
print("P-value:", format(test.pvalue, ".8g"))
print("95% CI:", round(ci.low, 4), "to",
      round(ci.high, 4))

# Customer-clustered AOV ratio test
# Delta method accounts for repeated orders

def ratio_statistics(data):

    mean_orders = data["orders"].mean()

    ratio = (
        data["gmv"].mean() / mean_orders
    )

    residual = (
        data["gmv"] - ratio * data["orders"]
    )

    variance = (
        residual.var(ddof=1)
        / (len(data) * mean_orders ** 2)
    )

    return ratio, variance

aov_c, var_c = ratio_statistics(control)
aov_t, var_t = ratio_statistics(treatment)

aov_difference = aov_t - aov_c

se = np.sqrt(var_c + var_t)

z = aov_difference / se

aov_p = 2 * stats.norm.sf(abs(z))

aov_lower = aov_difference - 1.96 * se
aov_upper = aov_difference + 1.96 * se

print("\nAOV SIGNIFICANCE")

print("Control AOV:", round(aov_c, 4))
print("Treatment AOV:", round(aov_t, 4))
print("Difference:", round(aov_difference, 4))
print("P-value:", round(aov_p, 6))
print("95% CI:", round(aov_lower, 4), "to",
      round(aov_upper, 4))

# Formal novelty effect test

night["created_at_ist"] = pd.to_datetime(
    night["created_at_ist"]
)

night["experiment_week"] = (
    (
        night["created_at_ist"]
        - pd.Timestamp("2026-09-28")
    ).dt.days // 7
) + 1

assert night["experiment_week"].between(1, 8).all()

early_counts = (
    night[night["experiment_week"] <= 4]
    .groupby("customer_id").size()
)

late_counts = (
    night[night["experiment_week"] >= 5]
    .groupby("customer_id").size()
)

users["early_orders"] = (
    users["customer_id"].map(early_counts)
    .fillna(0)
)

users["late_orders"] = (
    users["customer_id"].map(late_counts)
    .fillna(0)
)

users["frequency_change"] = (
    users["late_orders"] - users["early_orders"]
)

novelty_test = stats.ttest_ind(
    users.loc[
        users["experiment_group"] == "free_delivery",
        "frequency_change"
    ],
    users.loc[
        users["experiment_group"] == "control",
        "frequency_change"
    ],
    equal_var=False
)

novelty_ci = novelty_test.confidence_interval()

print("\nNOVELTY EFFECT SIGNIFICANCE")

print("P-value:",
      format(novelty_test.pvalue, ".8g"))

print("95% CI:",
      round(novelty_ci.low, 6), "to",
      round(novelty_ci.high, 6))

# Save statistical results

stat_results = pd.DataFrame([
    {
        "metric": "variable_margin_per_user",
        "difference": margin_difference,
        "p_value": test.pvalue,
        "ci_lower": ci.low,
        "ci_upper": ci.high
    },
    {
        "metric": "average_order_value",
        "difference": aov_difference,
        "p_value": aov_p,
        "ci_lower": aov_lower,
        "ci_upper": aov_upper
    },
    {
        "metric": "novelty_frequency_change",
        "difference": (
            novelty_ci.low + novelty_ci.high
        ) / 2,
        "p_value": novelty_test.pvalue,
        "ci_lower": novelty_ci.low,
        "ci_upper": novelty_ci.high
    }
])

summary.to_csv(
    REPORT_DIR / "experiment_profitability.csv"
)

stat_results.to_csv(
    REPORT_DIR / "experiment_additional_tests.csv",
    index=False
)

print("\nEXPERIMENT PROFITABILITY COMPLETED!")

