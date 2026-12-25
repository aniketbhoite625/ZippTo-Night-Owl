
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t

BASE = Path(__file__).resolve().parents[1]
REPORTS = BASE / "reports"

print("=" * 65)
print("BONUS 2 - FOUR WEEK NIGHT DEMAND FORECAST")
print("=" * 65)

# Load cleaned orders
orders = pd.read_csv(
    BASE / "data/processed/cleaned_orders.csv"
)

orders["order_date"] = pd.to_datetime(
    orders["order_date"]
)

launch = pd.Timestamp("2026-09-28")
end = pd.Timestamp("2026-11-23")

# Select post-launch night orders
night = orders[
    (orders["hour_band"] == "Night") &
    (orders["order_date"] >= launch) &
    (orders["order_date"] < end)
].copy()

night["experiment_week"] = (
    (night["order_date"] - launch).dt.days // 7
) + 1

weekly = (
    night.groupby("experiment_week")
    .size()
    .reindex(range(1, 9), fill_value=0)
    .reset_index(name="night_orders")
)

assert len(weekly) == 8
assert weekly["night_orders"].sum() == 29343

print("\nHISTORICAL WEEKLY NIGHT ORDERS")
print(weekly.to_string(index=False))

y = weekly["night_orders"].to_numpy(dtype=float)

# Forecasting models
def naive(history, horizon=1):
    return np.repeat(history[-1], horizon)


def moving_average(history, horizon=1):

    values = list(history)
    predictions = []

    for _ in range(horizon):

        prediction = np.mean(values[-3:])
        predictions.append(prediction)
        values.append(prediction)

    return np.array(predictions)


def linear_trend(history, horizon=1):

    x = np.arange(len(history))

    slope, intercept = np.polyfit(
        x, history, 1
    )

    future_x = np.arange(
        len(history),
        len(history) + horizon
    )

    predictions = (
        slope * future_x + intercept
    )

    return np.maximum(predictions, 0)


models = {
    "Naive": naive,
    "Moving Average": moving_average,
    "Linear Trend": linear_trend
}

# Rolling one-step backtesting
# Train on weeks 1-4, predict week 5
# Train on weeks 1-5, predict week 6
# Continue through week 8

evaluation = []
backtest_rows = []
model_errors = {}

for name, model in models.items():

    actuals = []
    predictions = []

    for i in range(4, len(y)):

        history = y[:i]

        prediction = float(
            model(history, 1)[0]
        )

        actual = y[i]

        actuals.append(actual)
        predictions.append(prediction)

        backtest_rows.append({
            "model": name,
            "test_week": i + 1,
            "actual": actual,
            "predicted": prediction,
            "absolute_error": abs(
                actual - prediction
            )
        })

    actuals = np.array(actuals)
    predictions = np.array(predictions)

    errors = actuals - predictions

    model_errors[name] = errors

    mae = np.mean(np.abs(errors))

    rmse = np.sqrt(
        np.mean(errors ** 2)
    )

    mape = 100 * np.mean(
        np.abs(errors / actuals)
    )

    evaluation.append({
        "model": name,
        "MAE": mae,
        "RMSE": rmse,
        "MAPE_pct": mape
    })

evaluation = (
    pd.DataFrame(evaluation)
    .sort_values("MAE")
    .reset_index(drop=True)
)

print("\nMODEL PERFORMANCE")
print(
    evaluation.round(4).to_string(index=False)
)

best_name = evaluation.loc[0, "model"]
best_model = models[best_name]

print("\nBEST MODEL:", best_name)

# Forecast next four weeks
predictions = best_model(y, 4)

# Approximate uncertainty bands
errors = model_errors[best_name]

error_std = np.std(errors, ddof=1)

critical_value = t.ppf(
    0.975,
    df=len(errors) - 1
)

forecast_rows = []

for i, prediction in enumerate(
    predictions, start=1
):

    week_start = end + pd.Timedelta(
        weeks=i - 1
    )

    week_end = week_start + pd.Timedelta(
        days=6
    )

    uncertainty = (
        critical_value *
        error_std *
        np.sqrt(i)
    )

    lower = max(
        0, prediction - uncertainty
    )

    upper = prediction + uncertainty

    forecast_rows.append({
        "forecast_week": 8 + i,
        "week_start": week_start.date(),
        "week_end": week_end.date(),
        "model": best_name,
        "forecast_orders": round(prediction),
        "approx_lower": round(lower),
        "approx_upper": round(upper)
    })

forecast = pd.DataFrame(forecast_rows)

print("\nFOUR WEEK DEMAND FORECAST")
print(forecast.to_string(index=False))

# Compare forecast with recent demand
last_four = y[-4:].sum()

forecast_total = (
    forecast["forecast_orders"].sum()
)

change_pct = (
    100 * (forecast_total - last_four)
    / last_four
)

print("\nBUSINESS SUMMARY")
print(
    "Last four weeks orders:",
    int(last_four)
)

print(
    "Next four weeks forecast:",
    int(forecast_total)
)

print(
    "Forecast demand change:",
    round(change_pct, 2),
    "%"
)

# Save outputs
weekly.to_csv(
    REPORTS / "bonus2_historical_weekly.csv",
    index=False
)

evaluation.to_csv(
    REPORTS / "bonus2_model_evaluation.csv",
    index=False
)

pd.DataFrame(backtest_rows).to_csv(
    REPORTS / "bonus2_backtesting.csv",
    index=False
)

forecast.to_csv(
    REPORTS / "bonus2_four_week_forecast.csv",
    index=False
)

print("\n" + "=" * 65)
print("BONUS 2 FORECASTING COMPLETED SUCCESSFULLY")
print("=" * 65)
