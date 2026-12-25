# ZippTo Night Owl Analytics

### India AI Open | Round 2 | Data Analyst (Build)

Developed by **Aniket Bhoite**

## Project Overview

ZippTo launched a midnight grocery delivery service
across Bengaluru, Mumbai, Gurugram and Hyderabad.

This project evaluates customer demand, operational
performance, unit economics and the effectiveness of
a randomized free-delivery experiment.

The objective is to determine whether the Night Owl
service should expand, optimize or discontinue
its current operating strategy.

## Project Links

- Live Dashboard: https://zippto-night-owl-analyticss.streamlit.app/
- Final Analysis Report: [PDF](reports/ZippTo_Final_Report.pdf)
- CFO Decision Memo: [PDF](reports/ZippTo_CFO_Memo.pdf)
- AI Judgment: [Documentation](reports/ai_judgment.md)

## Key Business Findings

| Metric | Result |
|---|---:|
| Raw transaction rows | 340,249 |
| Cleaned delivered orders (16 weeks) | 316,981 |
| Delivered orders since launch | 173,726 |
| Night orders | 29,343 |
| Night order share | 16.89% |
| Night average order value | INR 475.08 |
| Day average order value | INR 575.30 |
| Night customer repeat rate | 85.72% |
| Night on-time delivery | 80.31% |
| Day contribution margin per order | INR 97.17 |
| Night contribution margin per order | INR -21.52 |
| Total night contribution margin | INR -631,513.43 |
| Free-delivery order frequency lift | 14.85% |
| Free-delivery variable margin per user change | -30.96% |

## Business Recommendation

Delay broad expansion and discontinue blanket free
delivery in favor of controlled optimization tests.

Prioritize Bengaluru and Mumbai for optimization,
while reviewing operating costs and service coverage
in Gurugram and Hyderabad.

Demand is promising, but the current night operating
model is not sufficiently profitable.

## Core Deliverables

| Module | Deliverable |
|---|---|
| M1 | Data quality audit and cleaning |
| M2 | City and hour-band unit economics |
| M3 | Twelve business questions |
| M4 | Randomized experiment analysis |
| M5 | Interactive Streamlit dashboard |
| M6 | CFO decision memorandum |
| M7 | AI judgment and validation documentation |

## Bonus Analysis

### 1. Day Order Cannibalization

Night customers showed a 0.43% decline in daytime
orders. The change was not statistically significant
(p = 0.5914).

The analysis found no significant evidence of
daytime order cannibalization. The observational
comparison does not establish causality.

### 2. Four-Week Demand Forecast

Three forecasting approaches were compared:

- Naive forecast
- Moving average
- Linear trend

The naive model achieved the lowest backtest MAE
of 55 orders and a MAPE of approximately 1.53%.

The four-week forecast estimates 14,152 night orders
for 23 November to 20 December 2026.

Forecast reliability is limited by eight historical
weekly observations and four backtest periods.

### 3. AI-Powered Data Assistant

A Gemini-powered natural-language analytics assistant
converts business questions into read-only SQL.

Features include:

- Aggregate-only SQLite database
- SQL table and function allowlisting
- Query execution timeout
- Result size limits
- SQL transparency
- Business-friendly explanations
- User-provided API key
- Session usage limits

AI-generated results should be independently validated
before being used for business decisions.

## Interactive Dashboard

The dashboard includes six analytical sections:

1. Business Overview
2. Unit Economics
3. A/B Experiment
4. Store Drill-Down
5. AI - Ask Your Data
6. Advanced Analytics

Available filters:

- City
- Hour band
- Experiment week
- Experiment group

The public dashboard uses aggregate datasets and
precomputed repeat rates for 11,475 filter combinations.

The A/B Experiment and Advanced Analytics sections
present their own predefined analytical scopes.

## Technology Stack

- Python
- Pandas and NumPy
- SQLite and SQL
- SciPy
- Streamlit
- Plotly
- Gemini API
- ReportLab
- Git and GitHub

## Repository Structure

    ZippTo-Night-Owl/
    |-- dashboard/
    |   |-- app.py
    |   |-- public_app.py
    |-- data/
    |   |-- public/
    |   |-- processed/
    |-- src/
    |-- sql/
    |-- reports/
    |-- .streamlit/
    |-- .gitignore
    |-- requirements.txt
    |-- README.md

## Run the Public Dashboard Locally

Python 3.12 or newer is recommended.

Install dependencies:

    pip install -r requirements.txt

Launch the dashboard:

    python -m streamlit run dashboard/public_app.py

Open:

    http://localhost:8501

The public dashboard does not require the original
order-level dataset.

The AI assistant requires a valid Gemini API key,
which can be entered securely through the dashboard.

## Analysis Reproducibility

The source scripts and SQL queries document the
cleaning, transformation, statistical testing and
business analysis workflow.

Rebuilding the complete analysis requires access to
the original competition dataset, which is not
included in the public repository.

## Data Privacy and Security

The public edition is designed to exclude:

- Raw customer-level datasets
- Individual order and rider identifiers
- Exact transaction timestamps
- API credentials
- Original transaction-level SQLite database

Public dashboard exports contain aggregate metrics.
Store drill-down uses weekly totals.

Aggregate data reduces privacy risk but does not
guarantee anonymity. Redistribution remains subject
to the applicable competition data-sharing rules.

## Analytical Definitions

- Night: 00:00 to 04:00 IST
- Day: All other hours
- Launch date: 28 September 2026
- Post-launch analysis: Eight weeks
- Refunds: Linked to original delivered orders
- Contribution margin: Net revenue minus rider,
  packaging and applicable night store costs

## Limitations

- Eight weeks of post-launch observations
- Limited historical observations for forecasting
- Observational cannibalization comparisons
- Allocated fixed costs are not marginal costs
- AI-generated explanations require validation

## Author

**Aniket Bhoite**

Computer Engineering Graduate

Data Analytics | SQL | Python | Business Intelligence

Built for India AI Open - Round 2.
