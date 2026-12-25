
from pathlib import Path
import sqlite3
import pandas as pd

BASE = Path(__file__).resolve().parents[1]

SOURCE = BASE / "data/processed/zippto.db"
TARGET = BASE / "data/processed/chatbot_analytics.db"

print("=" * 65)
print("CREATING SAFE AI ANALYTICS DATABASE")
print("=" * 65)

with sqlite3.connect(
    SOURCE.as_uri() + "?mode=ro",
    uri=True
) as source:

    analytics = pd.read_sql_query("""
        SELECT
            city,
            hour_band,
            week,
            experiment_group,
            COUNT(*) AS delivered_orders,
            SUM(gmv) AS gross_gmv,
            SUM(discount) AS total_discount,
            SUM(delivery_fee) AS delivery_revenue,
            SUM(net_revenue) AS net_revenue,
            SUM(rider_cost_per_order) AS rider_cost,
            SUM(packaging_cost) AS packaging_cost,
            SUM(store_cost_per_order) AS night_store_cost,
            SUM(contribution_margin) AS contribution_margin,
            SUM(on_time) AS on_time_orders
        FROM final_orders_economics
        GROUP BY
            city,
            hour_band,
            week,
            experiment_group
    """, source)
    assert analytics["delivered_orders"].min() >= 10
    
    assignments = pd.read_sql_query("""
        SELECT
            experiment_group,
            COUNT(*) AS assigned_users
        FROM experiment_assignment
        GROUP BY experiment_group
    """, source)

with sqlite3.connect(TARGET) as target:

    analytics.to_sql(
        "business_metrics",
        target,
        if_exists="replace",
        index=False
    )

    assignments.to_sql(
        "experiment_users",
        target,
        if_exists="replace",
        index=False
    )

    report_tables = {
        "experiment_statistics":
            "experiment_statistics.csv",

        "experiment_weekly":
            "experiment_weekly_lift.csv",

        "experiment_profitability":
            "final_experiment_profitability.csv",

        "forecast":
            "bonus2_four_week_forecast.csv",

        "cannibalization":
            "bonus1_segment_analysis.csv",

        "refund_rates":
            "question_9.csv",

        "city_net_gmv":
            "question_2.csv",

        "night_repeat":
            "question_8.csv"
    }

    for table, filename in report_tables.items():

        df = pd.read_csv(
            BASE / "reports" / filename
        )

        df.to_sql(
            table,
            target,
            if_exists="replace",
            index=False
        )

        print(
            f"Created {table}: {len(df)} rows"
        )

    print("\nDATABASE TABLES:")

    tables = target.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """).fetchall()

    for table in tables:

        name = table[0]

        count = target.execute(
            f'SELECT COUNT(*) FROM "{name}"'
        ).fetchone()[0]

        print(f"{name}: {count} rows")

    print("\nRECONCILIATION CHECK:")

    checks = pd.read_sql_query("""
        SELECT
            hour_band,
            SUM(delivered_orders) AS orders,
            ROUND(
                SUM(gross_gmv)
                / SUM(delivered_orders), 2
            ) AS aov,
            ROUND(
                SUM(contribution_margin)
                / SUM(delivered_orders), 2
            ) AS margin_per_order
        FROM business_metrics
        GROUP BY hour_band
    """, target)

    print(checks.to_string(index=False))

    assert analytics["delivered_orders"].sum() == 173726

    assert analytics.loc[
        analytics["hour_band"] == "Night",
        "delivered_orders"
    ].sum() == 29343

    assert assignments["assigned_users"].sum() == 42000

print("\nDATABASE SIZE:")

print(
    round(TARGET.stat().st_size / 1024 / 1024, 2),
    "MB"
)

print("\nALL RECONCILIATION CHECKS PASSED")
print("SAFE ANALYTICS DATABASE CREATED")
