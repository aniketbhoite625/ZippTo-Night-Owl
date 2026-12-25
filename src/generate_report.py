
from pathlib import Path
from xml.sax.saxutils import escape
import re
import pandas as pd

from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle, PageBreak, Preformatted, KeepTogether
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.graphics.shapes import Drawing, String, Rect

BASE_DIR = Path(__file__).resolve().parents[1]
REPORT_DIR = BASE_DIR / "reports"
SQL_DIR = BASE_DIR / "sql"

NAVY = colors.HexColor("#14283F")
BLUE = colors.HexColor("#2563EB")
GREY = colors.HexColor("#64748B")

styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="ReportTitle",
    fontSize=30,
    leading=36,
    textColor=NAVY,
    spaceAfter=20
))

styles.add(ParagraphStyle(
    name="SectionTitle",
    keepWithNext=True,
    fontSize=18,
    leading=23,
    textColor=NAVY,
    spaceBefore=12,
    spaceAfter=12
))

styles.add(ParagraphStyle(
    name="ReportBody",
    fontSize=10,
    leading=15,
    spaceAfter=8
))

styles.add(ParagraphStyle(
    name="TableText",
    fontSize=7,
    leading=9
))

styles.add(ParagraphStyle(
    name="SQLCode",
    fontName="Courier",
    fontSize=7,
    leading=9,
    spaceAfter=10
))

styles.add(ParagraphStyle(
    name="MemoBody",
    fontSize=9,
    leading=12,
    spaceAfter=5
))


def clean_text(text):
    return (
        str(text)
        .replace("₹", "INR ")
        .replace("−", "-")
        .replace("–", "-")
        .replace("—", "-")
    )


def para(text, style="ReportBody"):
    return Paragraph(
        escape(clean_text(text)),
        styles[style]
    )


def heading(text):
    return para(text, "SectionTitle")


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(NAVY)
    canvas.line(40, 40, 555, 40)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(GREY)
    canvas.drawString(
        40, 26,
        "ZippTo Night Owl | Aniket Bhoite"
    )
    canvas.drawRightString(
        555, 26,
        f"Page {doc.page}"
    )
    canvas.restoreState()


def csv_table(filename):

    df = pd.read_csv(REPORT_DIR / filename)

    data = [[
        para(
            str(c).replace("_", " ").title(),
            "TableText"
        )
        for c in df.columns
    ]]

    for _, row in df.iterrows():

        values = []

        for value in row:

            if isinstance(value, float):
                if 0 < abs(value) < 0.001:
                    value = f"{value:.3e}"
                else:
                    value = f"{value:,.4f}".rstrip("0").rstrip(".")

            values.append(
                para(value, "TableText")
            )

        data.append(values)

    if len(df.columns) >= 9:
        data = [[para("Metric", "TableText")] + [
            para(f"Record {i+1}", "TableText")
            for i in range(len(df))
        ]] + [
            [data[0][j]] + [
                data[i+1][j]
                for i in range(len(df))
            ]
            for j in range(len(df.columns))
        ]
        widths = [115] + [
            400 / len(df)
        ] * len(df)
    else:
        widths = [515 / len(df.columns)] * len(df.columns)

    table = Table(
        data,
        colWidths=widths,
        repeatRows=1,
        hAlign="LEFT"
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#DCE7F5")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#F1F5F9")]),
        ("GRID", (0, 0), (-1, -1),
         0.3, colors.lightgrey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4)
    ]))

    return table


def add_markdown(story, filename, compact=False):

    content = (
        REPORT_DIR / filename
    ).read_text(encoding="utf-8-sig")

    if not content.strip():
        raise ValueError(f"Empty file: {filename}")

    for line in content.splitlines():

        line = line.strip()

        if not line:
            continue

        if line.startswith("# "):
            if not compact:
                story.append(heading(line[2:]))
            continue

        if line.startswith("##"):
            story.append(Paragraph(
                "<b>" + escape(
                    clean_text(line.lstrip("#").strip())
                ) + "</b>",
                styles["MemoBody" if compact else "ReportBody"]
            ))
            continue

        line = escape(clean_text(line))

        line = re.sub(
            r"\*\*(.*?)\*\*",
            r"<b>\1</b>",
            line
        )

        line = line.replace("`", "")

        story.append(Paragraph(
            line,
            styles["MemoBody" if compact else "ReportBody"]
        ))


def profitability_chart():

    drawing = Drawing(510, 175)

    values = [
        ("Bengaluru", 1.77),
        ("Mumbai", 9.41),
        ("Gurugram", 50.65),
        ("Hyderabad", 52.14)
    ]

    for i, (city, loss) in enumerate(values):

        y = 135 - i * 35

        drawing.add(String(
            0, y + 6, city, fontSize=10
        ))

        drawing.add(Rect(
            100, y, loss * 5.8, 20,
            fillColor=colors.HexColor("#DC6262"),
            strokeColor=None
        ))

        drawing.add(String(
            110 + loss * 5.8,
            y + 6,
            f"-INR {loss:.2f}",
            fontSize=9
        ))

    return drawing


# =========================================
# FINAL PROJECT REPORT
# =========================================

story = []

story.append(Spacer(1, 100))

story.append(para(
    "ZippTo - Night Owl",
    "ReportTitle"
))

story.append(heading(
    "Business Analytics & Experiment Evaluation"
))

story.append(Spacer(1, 25))

story.append(para(
    "India AI Open | Round 2 | Data Analyst (Gen AI)"
))

story.append(para("Prepared by: Aniket Bhoite"))

story.append(para(
    "Dataset period: 3 August - 22 November 2026"
))

story.append(para(
    "Launch period: 28 September - 22 November 2026"
))

story.append(para(
    "Tools: Python, Pandas, SQLite, SciPy, "
    "Streamlit, Plotly and ChatGPT"
))

story.append(PageBreak())

# Executive summary

story.append(heading("1. Executive Summary"))

story.append(para(
    "This project evaluates the operational and "
    "financial performance of ZippTo's Night Owl "
    "grocery delivery service across four cities."
))

story.append(para(
    "Night delivery generated 29,343 orders and "
    "INR 1.39 crore in gross GMV after launch, "
    "but incurred a contribution loss of INR 6.32 lakh."
))

story.append(para(
    "The free delivery experiment increased order "
    "frequency by 14.85%, while variable margin per "
    "assigned user declined by 30.96%."
))

story.append(para(
    "Recommendation: delay expansion, discontinue "
    "blanket free delivery and prioritize operational "
    "optimization in Bengaluru and Mumbai."
))

# Business definitions

story.append(heading("2. Business Definitions"))

definitions = [
    "Night: 00:00 to 04:00 IST, excluding 04:00.",
    "Day: 04:00 to midnight IST.",
    "Post-launch: on or after 28 September 2026.",
    "Business metrics use cleaned delivered orders.",
    "Net GMV = Gross GMV minus linked refunds.",
    "AOV = Gross GMV divided by delivered orders.",
    "On-time delivery = delivered minutes <= promised minutes.",
    "Night repeat rate = percentage of night customers "
    "placing at least two night orders.",
    "Net revenue = 22% of (GMV - discount) + delivery fee.",
    "Contribution margin = net revenue minus rider, "
    "packaging and applicable night store costs."
]

for item in definitions:
    story.append(para("- " + item))

story.append(PageBreak())

# M1 Data quality

story.append(heading("3. Data Quality and Cleaning"))

story.append(csv_table(
    "final_data_quality_audit.csv"
))

story.append(Spacer(1, 12))

quality_notes = [
    "Exact duplicate rows were removed first, followed "
    "by test orders and remaining duplicate records.",

    "Raw repeated order IDs totaled 3,702. Actual "
    "duplicate removal steps removed 3,691 rows. "
    "The difference of 11 results from the order of "
    "test filtering and deduplication.",

    "City aliases were standardized to Bengaluru, "
    "Mumbai, Gurugram and Hyderabad.",

    "102,281 city values were corrected during "
    "the initial cleaning phase.",

    "102,224 raw UTC timestamps were identified. "
    "UTC timestamps were converted to IST and "
    "local timestamps were interpreted as IST.",

    "All 10,005 cleaned negative refund records "
    "were linked to original delivered orders "
    "using the order ID without the -R suffix.",

    "Final validation found zero duplicate IDs, "
    "zero missing IST timestamps and zero missing "
    "delivery durations among delivered orders."
]

quality_notes.extend([
    "Raw test rows: 917; test rows removed after "
    "exact deduplication: 911; remaining test rows: zero.",

    "Raw missing promo codes: 280,899. Missing promo "
    "codes were not treated as invalid transactions.",

    "Raw missing delivery durations: 18,921 across "
    "all statuses. Final delivered-order missing "
    "durations: zero.",

    "Final cleaned transactions: 335,647, including "
    "316,981 delivered, 10,005 refunded and "
    "8,661 cancelled records.",

    "All refund records were linked successfully. "
    "4,303 refund timestamps differed from their "
    "original order hour band. Refund analysis uses "
    "the original order classification."
])

for note in quality_notes:
    story.append(para(note))

story.append(PageBreak())

# M2 Unit economics

story.append(heading("4. Unit Economics"))

story.append(csv_table(
    "final_unit_economics.csv"
))

story.append(Spacer(1, 12))

story.append(para(
    "Rider costs were assigned using the hourly "
    "cost sheet. Packaging cost was INR 7 per order."
))

story.append(para(
    "Night store operating cost was INR 2,300 per "
    "enabled store per night. Sixteen stores across "
    "56 nights generated 896 store-nights."
))

story.append(para(
    "Total fixed cost of INR 2,060,800 was fully "
    "allocated across the relevant store-night orders. "
    "No zero-order store-nights were observed."
))

story.append(heading(
    "Night Loss per Order by City"
))

story.append(profitability_chart())

story.append(para(
    "Bengaluru is closest to break-even, while "
    "Hyderabad has the highest loss per night order."
))

story.append(PageBreak())

story.append(heading(
    "City and Hour-Band Economics"
))

story.append(csv_table(
    "final_city_economics.csv"
))

story.append(PageBreak())

# M3 Business questions

story.append(heading(
    "5. Business Questions and Answers"
))

questions = [
    (1, "Total delivered orders",
     "316,981"),

    (2, "Net GMV by city since launch",
     "Bengaluru > Mumbai > Gurugram > Hyderabad"),

    (3, "Night order share",
     "16.89%"),

    (4, "Average order value",
     "Day: INR 575.30; Night: INR 475.08"),

    (5, "On-time delivery",
     "Day: 66.58%; Night: 80.31%"),

    (6, "Contribution margin per order",
     "Day: INR 97.17; Night: -INR 21.52"),

    (7, "Worst night margin per order",
     "Hyderabad: -INR 52.14"),

    (8, "Night customer repeat rate",
     "85.72%"),

    (9, "Refund rate",
     "Day: 1.81%; Night: 2.72%"),

    (10, "Duplicate rows removed",
     "3,691 actual removals; 3,702 raw repeated IDs"),

    (11, "Raw UTC timestamps",
     "102,224"),

    (12, "Night orders per assigned user",
     "Control: 0.6501; Free delivery: 0.7467; "
     "Lift: 14.85%")
]

query_refs = {
    1: "business_questions.sql - Query 1",
    2: "refund_questions.sql - Query 1",
    3: "business_questions.sql - Query 2",
    4: "business_questions.sql - Query 3",
    5: "business_questions.sql - Query 4",
    6: "economics_questions.sql - Query 1",
    7: "economics_questions.sql - Query 2",
    8: "business_questions.sql - Query 5",
    9: "refund_questions.sql - Query 2",
    10: "src/final_data_audit.py",
    11: "src/final_data_audit.py",
    12: "experiment_questions.sql"
}

for number, question, answer in questions:
    question_block = []

    question_block.append(para(
        f"Q{number}. {question}"
    ))

    question_block.append(para(
        f"Answer: {answer}"
    ))

    question_block.append(para(
        f"Query reference: {query_refs[number]}"
    ))

    filename = f"question_{number}.csv"

    if number in [6, 7]:

        sql_file = f"question_{number}_sql.csv"

        if (REPORT_DIR / sql_file).exists():
            filename = sql_file

    question_block.append(csv_table(filename))
    question_block.append(Spacer(1, 10))

    story.append(KeepTogether(question_block))

story.append(PageBreak())

# M4 Experiment

story.append(heading(
    "6. Free Delivery Experiment"
))

story.append(para(
    "42,000 customers were randomly assigned: "
    "20,902 control and 21,098 free delivery."
))

story.append(para(
    "Sample ratio mismatch test: p = 0.338879. "
    "No statistically significant imbalance was detected."
))

story.append(para(
    "Pre-launch order frequency balance: p = 0.825681. "
    "Pre-launch GMV balance: p = 0.533723."
))

story.append(heading("Statistical Methodology"))

story.append(para(
    "A chi-square test checks sample ratio mismatch. "
    "Customer-level Welch tests compare conversion, "
    "order frequency, GMV and variable margin, including "
    "assigned users with zero night orders. AOV is "
    "evaluated as a ratio metric. Statistical inference "
    "uses two-sided tests and 95% confidence intervals."
))

story.append(heading("Statistical Results"))

story.append(csv_table(
    "experiment_statistics.csv"
))

story.append(Spacer(1, 10))

story.append(para(
    "Order frequency increased significantly by 14.85%. "
    "The conversion-rate difference was not statistically "
    "significant (p = 0.377278)."
))

story.append(para(
    "Night GMV per assigned user increased by 15.10% "
    "with statistical significance."
))

story.append(heading(
    "Additional Statistical Tests"
))

story.append(csv_table(
    "experiment_additional_tests.csv"
))

story.append(para(
    "AOV difference was not significant (p = 0.708119). "
    "Variable margin per assigned user declined by "
    "INR 12.48, with a 95% confidence interval of "
    "-INR 14.16 to -INR 10.80."
))

story.append(PageBreak())

story.append(heading(
    "Experiment Profitability"
))

story.append(csv_table(
    "final_experiment_profitability.csv"
))

story.append(para(
    "Free delivery produced more orders but a lower "
    "contribution margin per order and per assigned user."
))

story.append(heading("Novelty Effect"))

story.append(csv_table(
    "experiment_weekly_lift.csv"
))

story.append(Spacer(1, 10))

story.append(para(
    "The frequency lift declined from 36.57% in "
    "Week 1 to approximately zero in Week 8."
))

story.append(para(
    "First four weeks lift: 22.37%. "
    "Last four weeks lift: 7.46%."
))

story.append(para(
    "The customer-level novelty effect test returned "
    "p = 5.47e-09, supporting a significant decline "
    "in the promotional effect."
))

story.append(PageBreak())


# M5 Dashboard

story.append(heading("7. Interactive Dashboard"))

story.append(para(
    "The Streamlit dashboard provides six KPI cards "
    "and four filters: city, hour band, experiment "
    "week and experiment group."
))

for feature in [
    "Business Overview: city, weekly and hourly trends.",
    "Unit Economics: contribution margin and cost breakdown.",
    "A/B Experiment: full experiment and novelty effect.",
    "Store Drill-Down: weekly store-level performance.",
    "AI - Ask Your Data: natural-language SQL analytics.",
    "Advanced Analytics: cannibalization and demand forecast."
]:
    story.append(para("- " + feature))

story.append(heading("Public Dashboard Architecture"))

story.append(para(
    "The public edition uses city-weekly, city-hourly "
    "and store-weekly aggregates. The three tables "
    "contain 128, 1,408 and 704 rows respectively. "
    "Each independently reconciles to 173,726 orders."
))

story.append(para(
    "A precomputed lookup preserves exact night repeat "
    "rates across 11,475 non-empty combinations of "
    "city, week and experiment-group filters."
))

story.append(para(
    "Customer IDs, individual order IDs, rider IDs "
    "and exact timestamps are excluded from public "
    "dashboard datasets. CSV exports contain aggregates."
))

story.append(heading("Dashboard Validation"))

story.append(para(
    "Default results: 173,726 orders, INR 558.37 AOV, "
    "INR 77.13 contribution margin per order, "
    "85.72% night repeat rate and 68.90% on-time delivery."
))

story.append(para(
    "Night filter results: 29,343 orders, INR 475.08 "
    "AOV, -INR 21.52 margin per order and 80.31% "
    "on-time delivery."
))

story.append(para(
    "Local and cloud runtime testing was completed. "
    "The public dashboard was deployed on Streamlit Community Cloud "
    "and anonymous access was verified in incognito mode. "
    "Only aggregate analytical results are published; "
    "the original dataset is excluded."
))

story.append(para(
    "Live dashboard: "
    '<link href="https://zippto-night-owl-analyticss.streamlit.app/" color="blue">'
    "https://zippto-night-owl-analyticss.streamlit.app/"
    "</link>"
))

story.append(para(
    "GitHub repository: "
    '<link href="https://github.com/aniketbhoite625/ZippTo-Night-Owl" color="blue">'
    "https://github.com/aniketbhoite625/ZippTo-Night-Owl"
    "</link>"
))

story.append(para(
    "Public dashboard: dashboard/public_app.py"
))

story.append(para(
    "Local command: python -m streamlit run "
    "dashboard/public_app.py"
))

story.append(PageBreak())

# M6 CFO Memo

story.append(heading("8. CFO Decision Memo"))

add_markdown(story, "cfo_memo.md", compact=True)

story.append(PageBreak())

# M7 AI Judgment

story.append(heading("9. AI Judgment"))

add_markdown(story, "ai_judgment.md")

story.append(PageBreak())


# Bonus analysis

story.append(heading("10. Bonus: Day Order Cannibalization"))

add_markdown(
    story, "bonus1_findings.md", compact=True
)

story.append(PageBreak())

story.append(heading("Cannibalization Statistical Tests"))

story.append(csv_table(
    "bonus1_statistical_tests.csv"
))

story.append(Spacer(1, 12))

story.append(para(
    "The observational comparison found no significant "
    "evidence of daytime cannibalization among night "
    "customers. It does not establish a causal effect "
    "of the Night Owl launch."
))

story.append(PageBreak())

story.append(heading("11. Bonus: Four-Week Demand Forecast"))

add_markdown(
    story, "bonus2_findings.md", compact=True
)

story.append(PageBreak())

story.append(heading("Forecast Model Comparison"))

story.append(csv_table(
    "bonus2_model_evaluation.csv"
))

story.append(Spacer(1, 12))

story.append(heading("Four-Week Forecast"))

story.append(csv_table(
    "bonus2_four_week_forecast.csv"
))

story.append(Spacer(1, 12))

story.append(para(
    "The selected naive model forecasts 3,538 orders "
    "per week, totaling 14,152 night orders. "
    "The forecast horizon is 23 November to "
    "20 December 2026, immediately after the dataset."
))

story.append(para(
    "The uncertainty bands are heuristic estimates, "
    "not calibrated 95% prediction intervals. "
    "Only eight historical weeks and four rolling "
    "backtest observations are available."
))

story.append(PageBreak())

story.append(heading("12. Bonus: AI Data Assistant"))

story.append(para(
    "The Gemini-powered assistant converts business "
    "questions into SQL and explains aggregate results "
    "in business-friendly language."
))

story.append(heading("Architecture"))

for item in [
    "User submits a natural-language business question.",
    "Gemini generates SQL using an approved database schema.",
    "SQL validation and SQLite authorization restrict access.",
    "A read-only aggregate database executes the query.",
    "Gemini explains the returned results.",
    "The dashboard displays the answer, SQL and result table."
]:
    story.append(para("- " + item))

story.append(heading("Security and Validation"))

for item in [
    "Aggregate-only SQLite database with 10 approved tables.",
    "Read-only connection and SQL authorizer.",
    "Allowed SQL functions and table access restrictions.",
    "Ten-second query timeout and 100-row result limit.",
    "User-provided API key and session usage limits.",
    "Tests blocked DROP, customer and order table access, "
    "PRAGMA and sqlite_master queries."
]:
    story.append(para("- " + item))

story.append(para(
    "Business questions were tested against known "
    "results for city orders, night profitability, "
    "AOV, demand forecasts and repeat rate."
))

story.append(para(
    "AI-generated SQL and explanations may still contain "
    "errors. The assistant is a decision-support tool "
    "and not an independent source of verified facts."
))

story.append(PageBreak())

# Conclusion

story.append(heading(
    "13. Conclusion and Recommendations"
))

story.append(para(
    "Night Owl has demonstrated demand, but its "
    "current operating model is not profitable."
))

story.append(para(
    "The recommended strategy is to prioritize "
    "profitability, discontinue blanket free delivery "
    "and optimize existing operations before expansion."
))

story.append(para(
    "Bengaluru and Mumbai should be considered for "
    "controlled optimization pilots. Gurugram and "
    "Hyderabad require deeper operational review."
))

story.append(para(
    "The analysis is limited to eight post-launch "
    "weeks and the supplied cost assumptions. "
    "Future profitability is not guaranteed."
))

story.append(PageBreak())

# SQL appendix

story.append(heading(
    "Appendix A - Reproducible SQL Queries"
))

sql_files = [
    "business_questions.sql",
    "refund_questions.sql",
    "economics_questions.sql",
    "experiment_questions.sql"
]

for filename in sql_files:

    story.append(heading(filename))

    code = (
        SQL_DIR / filename
    ).read_text(encoding="utf-8-sig")

    story.append(Preformatted(
        clean_text(code),
        styles["SQLCode"],
        maxLineLength=105
    ))

    story.append(Spacer(1, 15))

story.append(heading(
    "Appendix B - Data Quality Query Logic"
))

story.append(para(
    "Q10 and Q11 are reproduced using "
    "src/final_data_audit.py."
))

story.append(Preformatted(
    "Q10: exact_duplicates + phase2_removed\n"
    "Q11: raw['created_at'].astype(str)"
    ".str.endswith('Z').sum()",
    styles["SQLCode"]
))

# Generate main report

report_path = REPORT_DIR / "ZippTo_Final_Report.pdf"

doc = SimpleDocTemplate(
    str(report_path),
    pagesize=A4,
    rightMargin=40,
    leftMargin=40,
    topMargin=40,
    bottomMargin=55,
    title="ZippTo Night Owl Final Report",
    author="Aniket Bhoite"
)

doc.build(
    story,
    onFirstPage=footer,
    onLaterPages=footer
)

print("FINAL REPORT CREATED:")
print(report_path)


# =========================================
# SEPARATE CFO MEMO
# =========================================

memo_story = []

memo_story.append(heading(
    "ZippTo - CFO Decision Memo"
))

add_markdown(
    memo_story,
    "cfo_memo.md",
    compact=True
)

memo_path = REPORT_DIR / "ZippTo_CFO_Memo.pdf"

memo_doc = SimpleDocTemplate(
    str(memo_path),
    pagesize=A4,
    rightMargin=40,
    leftMargin=40,
    topMargin=30,
    bottomMargin=50,
    title="ZippTo CFO Decision Memo",
    author="Aniket Bhoite"
)

memo_doc.build(
    memo_story,
    onFirstPage=footer,
    onLaterPages=footer
)

print("\nCFO MEMO CREATED:")
print(memo_path)

print("\nALL PDF REPORTS GENERATED SUCCESSFULLY!")
