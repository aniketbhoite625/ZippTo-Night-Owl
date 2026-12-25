# ZippTo – Night Owl: AI Judgment Report

**Prepared by:** Aniket Bhoite  
**AI tool used:** ChatGPT

## 1. Where AI Assisted

ChatGPT was used throughout the project to assist with:

- Dataset inspection and identification of data quality issues.
- Python scripts for data cleaning and timestamp normalization.
- SQL query development for business questions.
- Contribution margin calculations and cost allocation.
- Statistical testing of the free delivery experiment.
- Streamlit dashboard development and debugging.
- Interpretation of business findings and preparation of the CFO memo.

## 2. How AI Outputs Were Validated

AI-generated outputs were not accepted without verification. The following validation steps were performed:

- Compared raw and cleaned dataset row counts.
- Checked for remaining duplicate order IDs and missing timestamps.
- Cross-verified Python calculations against SQL query results.
- Reconciled allocated night store costs with the total fixed cost of ₹20,60,800.
- Used statistical significance tests and 95% confidence intervals to evaluate experiment outcomes.
- Compared dashboard KPIs against previously calculated results and tested interactive filters.

## 3. AI Mistake Identified and Corrected

During refund analysis, the initial AI-assisted approach attempted to join refund records directly with delivered orders using the order ID.

This resulted in zero matching refund records.

Further inspection revealed that refund order IDs contained an additional `-R` suffix. The linkage logic was corrected by removing this suffix before joining refund records with their original delivered orders.

**Validation after correction:**

- Total refund records: 10,005
- Successfully matched records: 10,005
- Unmatched records: 0
- Customer ID mismatches: 0
- City mismatches: 0

Additionally, 4,303 refund records had a different hour-band classification from their original orders. Refunds were therefore attributed to the original order's hour band and launch period.

This correction prevented incorrect refund rates and net GMV calculations.

## 4. Human Judgment and Business Decisions

The business recommendation was based on validated analytical results rather than order growth alone.

Although free delivery increased order frequency by 14.85%, variable contribution margin per assigned user declined by 30.96%. The promotional benefit also weakened substantially over eight weeks.

Based on these findings, the proposed strategy is to discontinue blanket free delivery, optimize existing night operations and delay further expansion until profitability improves.

## 5. Limitations

AI-generated code may contain incorrect assumptions, calculation errors or inefficient logic. Statistical significance does not automatically imply business profitability, and historical results do not guarantee future performance.

## Conclusion

AI served as a development and analytical assistant. Data validation, reconciliation, statistical testing and business reasoning were essential to producing reliable recommendations.