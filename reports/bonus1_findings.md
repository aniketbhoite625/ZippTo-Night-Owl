# Bonus 1 – Daytime Ordering Behaviour and Cannibalization

## Objective

Evaluate whether Night Owl customers reduced their daytime ordering after the launch of nighttime delivery.

## Methodology

Two equal eight-week periods were compared:

- Pre-launch: 3 August to 27 September 2026.
- Post-launch: 28 September to 22 November 2026.

Customer-level metrics were calculated using cleaned delivered orders. All 42,000 assigned customers were included, including customers with zero orders.

Paired t-tests were used for within-customer comparisons, and Welch's t-tests were used for randomized experiment comparisons, with 95% confidence intervals.

## Key Findings

Among 8,968 post-launch night customers:

- Daytime orders decreased from 30,975 to 30,842.
- Daytime order volume decreased by 0.43%.
- Daytime GMV decreased by 0.73%.
- Customers placed 29,343 post-launch night orders.
- The daytime order decline was not statistically significant (p = 0.5914).
- The 95% confidence interval for daytime order change per customer was -0.0690 to 0.0393.

Among 33,032 other customers, daytime orders increased by 1.12%.

## Randomized Experiment Findings

Free delivery increased total post-launch orders per assigned user from 4.0714 to 4.2006, an increase of approximately 3.17%.

The difference was statistically significant (p = 0.000115), with a 95% confidence interval of 0.0635 to 0.1949 additional orders per assigned user.

The treatment effect on daytime order change was not statistically significant (p = 0.1252).

Daytime GMV change improved by INR 38.53 per assigned user relative to control (p = 0.0184), although this result should be interpreted cautiously because multiple outcomes were tested.

## Business Recommendation

There is no statistically significant evidence of daytime order cannibalization. Night Owl appears to generate additional demand, but expansion should remain conditional on achieving sustainable contribution margins.

## Limitations

Night customers were identified using post-launch behaviour. Their before-and-after comparison is descriptive and does not establish the causal effect of the Night Owl launch.

The randomized experiment estimates the effect of free delivery rather than the overall effect of launching nighttime delivery.

A non-significant result does not prove that cannibalization is absent.

## Reproducibility

- src/bonus1_cannibalization.py
- reports/bonus1_segment_analysis.csv
- reports/bonus1_experiment_analysis.csv
- reports/bonus1_statistical_tests.csv
- data/processed/bonus1_customer_metrics.csv