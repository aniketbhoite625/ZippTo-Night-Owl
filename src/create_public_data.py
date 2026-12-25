from pathlib import Path
import pandas as pd
import numpy as np

BASE = Path(__file__).resolve().parents[1]
SOURCE = BASE / "data/processed/final_orders_economics.csv"
OUTPUT = BASE / "data/public"

OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(SOURCE)

df["order_date"] = pd.to_datetime(df["order_date"])

df["experiment_week"] = (
    (df["order_date"] - pd.Timestamp("2026-09-28"))
    .dt.days // 7
) + 1

df["on_time"] = (
    df["on_time"].astype(str)
    .str.lower()
    .isin(["true", "1", "1.0"])
    .astype(int)
)

metrics = {
    "delivered_orders": ("order_id", "count"),
    "gmv": ("gmv", "sum"),
    "net_revenue": ("net_revenue", "sum"),
    "rider_cost_per_order": ("rider_cost_per_order", "sum"),
    "packaging_cost": ("packaging_cost", "sum"),
    "store_cost_per_order": ("store_cost_per_order", "sum"),
    "contribution_margin": ("contribution_margin", "sum"),
    "on_time_orders": ("on_time", "sum")
}

levels = {
    "city_weekly.csv": [
        "city", "hour_band",
        "experiment_week", "experiment_group"
    ],
    "city_hourly.csv": [
        "city", "hour_band", "hour",
        "experiment_week", "experiment_group"
    ],
    "store_weekly.csv": [
        "city", "store_id", "hour_band",
        "experiment_week", "experiment_group"
    ]
}

print("=== GENERATING PUBLIC ANALYTICS DATA ===")

for filename, columns in levels.items():

    result = (
        df.groupby(columns)
        .agg(**metrics)
        .reset_index()
    )

    assert result["delivered_orders"].sum() == len(df)
    assert result["delivered_orders"].min() >= 10

    for column in [
        "gmv",
        "net_revenue",
        "rider_cost_per_order",
        "packaging_cost",
        "store_cost_per_order",
        "contribution_margin"
    ]:
        assert np.isclose(
            result[column].sum(),
            df[column].sum(),
            rtol=0,
            atol=0.01
        )

    assert result["on_time_orders"].sum() == df["on_time"].sum()

    result.to_csv(
        OUTPUT / filename,
        index=False
    )

    print(
        filename,
        "| Rows:", len(result),
        "| Orders:", result["delivered_orders"].sum(),
        "| Min group:", result["delivered_orders"].min()
    )

print("\n=== PUBLIC DATA FILES ===")

for path in sorted(OUTPUT.glob("*.csv")):
    print(
        path.name,
        round(path.stat().st_size / 1024, 2),
        "KB"
    )

print("\nALL RECONCILIATION CHECKS PASSED")
print("PUBLIC AGGREGATE DATA CREATED")
