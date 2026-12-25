
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import ttest_rel, ttest_ind

BASE = Path(__file__).resolve().parents[1]
REPORTS = BASE / "reports"

print("=" * 65)
print("BONUS 1 - DAY ORDERING & CANNIBALIZATION")
print("=" * 65)

# Load data
orders = pd.read_csv(
    BASE / "data/processed/cleaned_orders.csv"
)

assignment = pd.read_csv(
    BASE / "data/raw/experiment_assignment.csv"
)

# Validate assignment uniqueness
assert assignment["customer_id"].is_unique

# Identify post-launch night customers
night_orders = orders[
    (orders["since_launch"] == 1) &
    (orders["hour_band"] == "Night")
].copy()

night_customers = set(
    night_orders["customer_id"].unique()
)

print("\nTotal night customers:", len(night_customers))

# Select daytime orders
day_orders = orders[
    orders["hour_band"] == "Day"
].copy()

pre_day = day_orders[
    day_orders["since_launch"] == 0
]

post_day = day_orders[
    day_orders["since_launch"] == 1
]

# Customer-level pre-launch metrics
pre_metrics = pre_day.groupby("customer_id").agg(
    pre_day_orders=("order_id", "count"),
    pre_day_gmv=("gmv", "sum")
).reset_index()

# Customer-level post-launch metrics
post_metrics = post_day.groupby("customer_id").agg(
    post_day_orders=("order_id", "count"),
    post_day_gmv=("gmv", "sum")
).reset_index()

# Night order metrics
night_metrics = night_orders.groupby("customer_id").agg(
    post_night_orders=("order_id", "count"),
    post_night_gmv=("gmv", "sum")
).reset_index()

# Include all assigned customers, including zero-order users
customers = assignment[
    ["customer_id", "experiment_group"]
].copy()

customers = customers.merge(
    pre_metrics, on="customer_id", how="left"
)

customers = customers.merge(
    post_metrics, on="customer_id", how="left"
)

customers = customers.merge(
    night_metrics, on="customer_id", how="left"
)

metric_columns = [
    "pre_day_orders",
    "pre_day_gmv",
    "post_day_orders",
    "post_day_gmv",
    "post_night_orders",
    "post_night_gmv"
]

customers[metric_columns] = (
    customers[metric_columns].fillna(0)
)

customers["customer_segment"] = np.where(
    customers["customer_id"].isin(night_customers),
    "Night Customers",
    "Other Customers"
)

# Calculate changes
customers["day_order_change"] = (
    customers["post_day_orders"] -
    customers["pre_day_orders"]
)

customers["day_gmv_change"] = (
    customers["post_day_gmv"] -
    customers["pre_day_gmv"]
)

customers["post_total_orders"] = (
    customers["post_day_orders"] +
    customers["post_night_orders"]
)

# Reconciliation checks
assert len(customers) == len(assignment)
assert customers["post_night_orders"].sum() == len(night_orders)
assert customers["pre_day_orders"].sum() == len(pre_day)
assert customers["post_day_orders"].sum() == len(post_day)

print("\nAll reconciliation checks passed.")

# Safe percentage change
def pct_change(before, after):
    if before == 0:
        return np.nan
    return 100 * (after - before) / before

# Segment analysis
results = []

for segment, group in customers.groupby("customer_segment"):

    pre_orders = group["pre_day_orders"].sum()
    post_orders = group["post_day_orders"].sum()

    pre_gmv = group["pre_day_gmv"].sum()
    post_gmv = group["post_day_gmv"].sum()

    test = ttest_rel(
        group["post_day_orders"],
        group["pre_day_orders"]
    )

    ci = test.confidence_interval(
        confidence_level=0.95
    )

    results.append({
        "customer_segment": segment,
        "customers": len(group),
        "pre_day_orders": pre_orders,
        "post_day_orders": post_orders,
        "day_order_change_pct": pct_change(
            pre_orders, post_orders
        ),
        "pre_day_orders_per_user": (
            pre_orders / len(group)
        ),
        "post_day_orders_per_user": (
            post_orders / len(group)
        ),
        "pre_day_gmv": pre_gmv,
        "post_day_gmv": post_gmv,
        "day_gmv_change_pct": pct_change(
            pre_gmv, post_gmv
        ),
        "post_night_orders": (
            group["post_night_orders"].sum()
        ),
        "mean_day_order_change": (
            group["day_order_change"].mean()
        ),
        "p_value": test.pvalue,
        "ci_lower": ci.low,
        "ci_upper": ci.high
    })

segment_summary = pd.DataFrame(results)

print("\nCUSTOMER SEGMENT ANALYSIS")
print(segment_summary.round(4).to_string(index=False))

# Randomized experiment analysis
# Include every assigned user to preserve randomization
experiment_summary = customers.groupby(
    "experiment_group"
).agg(
    assigned_users=("customer_id", "count"),
    pre_day_orders=("pre_day_orders", "mean"),
    post_day_orders=("post_day_orders", "mean"),
    day_order_change=("day_order_change", "mean"),
    pre_day_gmv=("pre_day_gmv", "mean"),
    post_day_gmv=("post_day_gmv", "mean"),
    day_gmv_change=("day_gmv_change", "mean"),
    post_night_orders=("post_night_orders", "mean"),
    post_total_orders=("post_total_orders", "mean")
).reset_index()

print("\nRANDOMIZED EXPERIMENT ANALYSIS")
print(experiment_summary.round(4).to_string(index=False))

control = customers[
    customers["experiment_group"] == "control"
]

treatment = customers[
    customers["experiment_group"] == "free_delivery"
]

# Welch t-tests on customer-level metrics
statistical_results = []

for metric in [
    "day_order_change",
    "day_gmv_change",
    "post_day_orders",
    "post_total_orders"
]:

    test = ttest_ind(
        treatment[metric],
        control[metric],
        equal_var=False
    )

    ci = test.confidence_interval(
        confidence_level=0.95
    )

    difference = (
        treatment[metric].mean() -
        control[metric].mean()
    )

    statistical_results.append({
        "metric": metric,
        "control_mean": control[metric].mean(),
        "treatment_mean": treatment[metric].mean(),
        "difference": difference,
        "p_value": test.pvalue,
        "ci_lower": ci.low,
        "ci_upper": ci.high,
        "significant": test.pvalue < 0.05
    })

statistics = pd.DataFrame(statistical_results)

print("\nSTATISTICAL SIGNIFICANCE TESTS")
print(statistics.round(6).to_string(index=False))

# Save reports
segment_summary.to_csv(
    REPORTS / "bonus1_segment_analysis.csv",
    index=False
)

experiment_summary.to_csv(
    REPORTS / "bonus1_experiment_analysis.csv",
    index=False
)

statistics.to_csv(
    REPORTS / "bonus1_statistical_tests.csv",
    index=False
)

customers.to_csv(
    BASE / "data/processed/bonus1_customer_metrics.csv",
    index=False
)

print("\n" + "=" * 65)
print("BONUS 1 ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 65)
