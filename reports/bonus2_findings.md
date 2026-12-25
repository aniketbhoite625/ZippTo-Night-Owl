# Bonus 2 – Four-Week Night Demand Forecasting

## Objective

Forecast Night Owl delivery demand for the four weeks following the observed eight-week launch period to support operational planning and resource allocation.

## Methodology

Historical night orders from 28 September to 22 November 2026 were aggregated into eight weekly observations, representing 29,343 delivered night orders.

Three forecasting models were evaluated:

- Naive Forecasting
- Three-Week Moving Average
- Linear Trend Forecasting

Rolling one-step-ahead backtesting was conducted for Weeks 5 to 8 without using future observations during model training.

Models were evaluated using Mean Absolute Error (MAE), Root Mean Squared Error (RMSE), and Mean Absolute Percentage Error (MAPE).

## Model Evaluation

| Model | MAE | RMSE | MAPE |
|---|---:|---:|---:|
| Naive | 55.00 | 63.30 | 1.53% |
| Moving Average | 57.25 | 86.77 | 1.62% |
| Linear Trend | 118.14 | 134.10 | 3.29% |

The Naive model was selected because it achieved the lowest error across all three evaluation metrics.

## Four-Week Forecast

| Period | Forecast Orders | Approximate Lower | Approximate Upper |
|---|---:|---:|---:|
| 23–29 November | 3,538 | 3,306 | 3,770 |
| 30 November–6 December | 3,538 | 3,210 | 3,866 |
| 7–13 December | 3,538 | 3,137 | 3,939 |
| 14–20 December | 3,538 | 3,075 | 4,001 |

Total forecast demand: 14,152 night orders.

Previous four-week demand: 14,280 night orders.

Expected change: -0.90%.

## Key Findings

- Night demand declined by approximately 10.34% between the first and eighth launch weeks.
- Recent weekly demand remained relatively stable.
- The selected model achieved a historical backtesting MAPE of 1.53%.
- The forecast does not indicate substantial near-term demand growth.

## Business Recommendation

Maintain flexible rider staffing and inventory planning based on approximately 3,538 weekly night orders.

Prioritize contribution margin improvement and existing store utilization rather than aggressive expansion.

Monitor actual demand weekly and update the forecast as new observations become available.

## Limitations

Only eight post-launch weekly observations and four backtesting observations were available.

Model selection and error evaluation used the same backtesting observations. Therefore, the reported MAPE should not be treated as independently validated future accuracy.

The uncertainty ranges are approximate planning bands rather than calibrated 95% prediction intervals.

The forecast assumes broadly similar operating conditions and does not separately estimate the impact of discontinuing free delivery, holidays, promotional changes, or store expansion.

## Reproducibility

- src/bonus2_forecasting.py
- reports/bonus2_historical_weekly.csv
- reports/bonus2_model_evaluation.csv
- reports/bonus2_backtesting.csv
- reports/bonus2_four_week_forecast.csv