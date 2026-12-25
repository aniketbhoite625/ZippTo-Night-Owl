
import pandas as pd
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"

# Load datasets
orders = pd.read_csv(
    PROCESSED_DIR / "cleaned_orders.csv"
)

stores = pd.read_csv(RAW_DIR / "stores.csv")

rider_cost = pd.read_csv(
    RAW_DIR / "cost_rider_by_hour.csv"
)

with open(RAW_DIR / "cost_sheet.json") as file:
    costs = json.load(file)

# Launch period: 8 weeks
launch_date = pd.Timestamp("2026-09-28")
end_date = launch_date + pd.Timedelta(weeks=8)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

orders = orders[
    (orders["created_at_ist"] >= launch_date)
    & (orders["created_at_ist"] < end_date)
].copy()

orders["order_date"] = (
    orders["created_at_ist"].dt.normalize()
)

# Join rider costs using order hour
orders = orders.merge(
    rider_cost,
    on="hour",
    how="left",
    validate="many_to_one"
)

assert orders["rider_cost_per_order"].notna().all()

# Revenue calculation
orders["net_revenue"] = (
    costs["gross_margin_on_goods"]
    * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

orders["packaging_cost"] = (
    costs["packaging_cost_per_order"]
)

# Margin before fixed store costs
orders["margin_before_store_cost"] = (
    orders["net_revenue"]
    - orders["rider_cost_per_order"]
    - orders["packaging_cost"]
)

# Identify night-enabled stores
night_stores = stores[
    stores["night_enabled"] == True
].copy()

# Create every store-night combination
dates = pd.DataFrame({
    "order_date": pd.date_range(
        start=launch_date,
        periods=56,
        freq="D"
    )
})

store_nights = night_stores.merge(
    dates, how="cross"
)

# Count orders for each store-night
night_orders = orders[
    orders["hour_band"] == "Night"
]

night_counts = (
    night_orders
    .groupby(["store_id", "order_date"])
    .size()
    .reset_index(name="night_orders")
)

store_nights = store_nights.merge(
    night_counts,
    on=["store_id", "order_date"],
    how="left"
)

store_nights["night_orders"] = (
    store_nights["night_orders"]
    .fillna(0)
    .astype(int)
)

store_nights["store_cost"] = (
    costs["night_store_cost_per_store_per_night_inr"]
)

# City-wise fixed store costs
city_cost = (
    store_nights.groupby("city")["store_cost"]
    .sum()
)

# Day and night summary
summary = orders.groupby("hour_band").agg(
    total_orders=("order_id", "count"),
    total_gmv=("gmv", "sum"),
    net_revenue=("net_revenue", "sum"),
    rider_cost=("rider_cost_per_order", "sum"),
    packaging_cost=("packaging_cost", "sum"),
    margin_before_store_cost=(
        "margin_before_store_cost", "sum"
    )
)

summary["store_cost"] = 0.0

summary.loc["Night", "store_cost"] = (
    store_nights["store_cost"].sum()
)

summary["contribution_margin"] = (
    summary["margin_before_store_cost"]
    - summary["store_cost"]
)

summary["margin_per_order"] = (
    summary["contribution_margin"]
    / summary["total_orders"]
)

# City-wise night profitability
city_summary = night_orders.groupby("city").agg(
    total_orders=("order_id", "count"),
    margin_before_store_cost=(
        "margin_before_store_cost", "sum"
    )
)

city_summary["store_cost"] = city_cost

city_summary["contribution_margin"] = (
    city_summary["margin_before_store_cost"]
    - city_summary["store_cost"]
)

city_summary["margin_per_order"] = (
    city_summary["contribution_margin"]
    / city_summary["total_orders"]
)

city_summary = city_summary.sort_values(
    "margin_per_order"
)

# Display results
print("=" * 60)
print("ZIPPTO - UNIT ECONOMICS")
print("=" * 60)

print("Night Enabled Stores:", len(night_stores))
print("Total Store Nights:", len(store_nights))

print("Zero Order Store Nights:",
      (store_nights["night_orders"] == 0).sum())

print("Total Night Store Cost:",
      store_nights["store_cost"].sum())

print("\nQUESTION 6 - DAY VS NIGHT MARGIN")
print(summary.round(2).to_string())

print("\nQUESTION 7 - CITY WISE NIGHT MARGIN")
print(city_summary.round(2).to_string())

print("\nWorst Performing City:",
      city_summary.index[0])

# Save reports
summary.round(2).to_csv(
    REPORT_DIR / "unit_economics_summary.csv"
)

city_summary.round(2).to_csv(
    REPORT_DIR / "city_night_profitability.csv"
)

store_nights.to_csv(
    PROCESSED_DIR / "store_nights.csv",
    index=False
)

orders.to_csv(
    PROCESSED_DIR / "orders_economics.csv",
    index=False
)

print("\nUNIT ECONOMICS COMPLETED!")
