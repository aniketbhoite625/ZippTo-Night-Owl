
import pandas as pd
import numpy as np
from scipy import stats
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

orders = pd.read_csv(
    DATA_DIR / "cleaned_orders.csv"
)

assignment = pd.read_csv(
    RAW_DIR / "experiment_assignment.csv"
)

print("=" * 60)
print("ZIPPTO - EXPERIMENT STATISTICAL ANALYSIS")
print("=" * 60)

# 1. Sample ratio mismatch test

group_counts = (
    assignment["experiment_group"]
    .value_counts()
)

expected = [
    len(assignment) / 2,
    len(assignment) / 2
]

chi2, srm_p = stats.chisquare(
    group_counts.values,
    f_exp=expected
)

print("\n1. SAMPLE RATIO MISMATCH TEST")
print(group_counts)
print("Chi-square:", round(chi2, 4))
print("P-value:", round(srm_p, 6))

print(
    "Result:",
    "No significant imbalance"
    if srm_p >= 0.05
    else "Significant imbalance detected"
)

# 2. Customer-level night orders

night_orders = orders[
    (orders["since_launch"] == 1)
    & (orders["hour_band"] == "Night")
]

customer_metrics = (
    night_orders.groupby("customer_id")
    .agg(
        night_orders=("order_id", "count"),
        night_gmv=("gmv", "sum")
    )
    .reset_index()
)

users = assignment.merge(
    customer_metrics,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

users["night_orders"] = (
    users["night_orders"].fillna(0)
)

users["night_gmv"] = (
    users["night_gmv"].fillna(0)
)

users["converted"] = (
    users["night_orders"] > 0
).astype(int)

assert len(users) == 42000
assert users["night_orders"].sum() == 29343

# 3. Pre-launch balance

pre_orders = orders[
    orders["since_launch"] == 0
]

pre_metrics = (
    pre_orders.groupby("customer_id")
    .agg(
        pre_orders=("order_id", "count"),
        pre_gmv=("gmv", "sum")
    )
    .reset_index()
)

users = users.merge(
    pre_metrics,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

users[["pre_orders", "pre_gmv"]] = (
    users[["pre_orders", "pre_gmv"]]
    .fillna(0)
)

control = users[
    users["experiment_group"] == "control"
]

treatment = users[
    users["experiment_group"] == "free_delivery"
]

print("\n2. PRE-LAUNCH BALANCE")

for metric in ["pre_orders", "pre_gmv"]:

    test = stats.ttest_ind(
        treatment[metric],
        control[metric],
        equal_var=False
    )

    print("\nMetric:", metric)

    print(
        "Control Mean:",
        round(control[metric].mean(), 4)
    )

    print(
        "Treatment Mean:",
        round(treatment[metric].mean(), 4)
    )

    print(
        "P-value:",
        round(test.pvalue, 6)
    )

# 4. Statistical significance
# and confidence intervals

results = []

metrics = [
    "night_orders",
    "converted",
    "night_gmv"
]

print("\n3. POST-LAUNCH STATISTICAL TESTS")

for metric in metrics:

    a = control[metric]
    b = treatment[metric]

    control_mean = a.mean()
    treatment_mean = b.mean()

    difference = treatment_mean - control_mean

    test = stats.ttest_ind(
        b, a, equal_var=False
    )

    ci = test.confidence_interval(
        confidence_level=0.95
    )

    lift = (
        (treatment_mean / control_mean - 1) * 100
        if control_mean != 0
        else np.nan
    )

    result = {
        "metric": metric,
        "control_mean": control_mean,
        "treatment_mean": treatment_mean,
        "difference": difference,
        "lift_pct": lift,
        "p_value": test.pvalue,
        "ci_lower": ci.low,
        "ci_upper": ci.high,
        "significant": test.pvalue < 0.05
    }

    results.append(result)

    print("\nMetric:", metric)

    print(
        "Control Mean:",
        round(control_mean, 4)
    )

    print(
        "Treatment Mean:",
        round(treatment_mean, 4)
    )

    print(
        "Lift %:",
        round(lift, 2)
    )

    print(
        "P-value:",
        format(test.pvalue, ".8g")
    )

    print(
        "95% Confidence Interval:",
        round(ci.low, 6),
        "to",
        round(ci.high, 6)
    )

    print(
        "Statistically Significant:",
        test.pvalue < 0.05
    )

# 5. Save reports

pd.DataFrame(results).to_csv(
    REPORT_DIR / "experiment_statistics.csv",
    index=False
)

users.to_csv(
    DATA_DIR / "experiment_customer_metrics.csv",
    index=False
)

print("\nEXPERIMENT STATISTICS COMPLETED!")
