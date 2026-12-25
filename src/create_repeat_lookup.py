from pathlib import Path
import pandas as pd
import numpy as np

BASE = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    BASE / "data/processed/final_orders_economics.csv",
    usecols=[
        "customer_id", "city", "hour_band",
        "order_date", "experiment_group"
    ]
)

df = df[df["hour_band"] == "Night"].copy()

df["experiment_week"] = (
    (pd.to_datetime(df["order_date"])
     - pd.Timestamp("2026-09-28")).dt.days // 7
) + 1

cities = sorted(df["city"].unique())
groups = sorted(df["experiment_group"].unique())
weeks = list(range(1, 9))

assert len(cities) == 4
assert len(groups) == 2

customer_codes, customers = pd.factorize(
    df["customer_id"]
)

city_codes = df["city"].map(
    {v: i for i, v in enumerate(cities)}
).to_numpy()

group_codes = df["experiment_group"].map(
    {v: i for i, v in enumerate(groups)}
).to_numpy()

week_codes = (
    df["experiment_week"].to_numpy() - 1
)

assert week_codes.min() == 0
assert week_codes.max() == 7

cube = np.zeros(
    (4, 2, 8, len(customers)),
    dtype=np.int32
)

np.add.at(
    cube,
    (city_codes, group_codes,
     week_codes, customer_codes),
    1
)

def selected(values, mask):
    return [
        value for i, value in enumerate(values)
        if mask & (1 << i)
    ]

results = []

print("=== GENERATING REPEAT RATE LOOKUP ===")

for cm in range(1, 16):

    ci = [i for i in range(4) if cm & (1 << i)]

    city_cube = cube[ci].sum(axis=0)

    for gm in range(1, 4):

        gi = [i for i in range(2) if gm & (1 << i)]

        weekly = city_cube[gi].sum(axis=0)

        for wm in range(1, 256):

            wi = [
                i for i in range(8)
                if wm & (1 << i)
            ]

            counts = weekly[wi].sum(axis=0)

            active = int((counts > 0).sum())
            repeat = int((counts >= 2).sum())

            rate = (
                round(100 * repeat / active, 6)
                if active >= 10
                and repeat >= 10
                and active - repeat >= 10
                else None
            )

            results.append({
                "cities": "|".join(selected(cities, cm)),
                "groups": "|".join(selected(groups, gm)),
                "weeks": "|".join(
                    map(str, selected(weeks, wm))
                ),
                "repeat_rate": rate
            })

    print("City combination", cm, "of 15 complete")

lookup = pd.DataFrame(results)

assert len(lookup) == 11475

baseline = lookup[
    (lookup["cities"] == "|".join(cities))
    & (lookup["groups"] == "|".join(groups))
    & (lookup["weeks"] == "1|2|3|4|5|6|7|8")
].iloc[0]

assert round(baseline["repeat_rate"], 2) == 85.72

output = BASE / "data/public/repeat_rate_lookup.csv"

lookup.to_csv(output, index=False)

print("\n=== RECONCILIATION ===")
print("Lookup combinations:", len(lookup))
print("Suppressed combinations:",
      lookup["repeat_rate"].isna().sum())
print("Overall repeat rate:",
      round(baseline["repeat_rate"], 2))
print("Customer IDs exported: 0")
print("File size KB:",
      round(output.stat().st_size / 1024, 2))

print("REPEAT RATE LOOKUP CREATED")
