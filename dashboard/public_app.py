
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import sys
import time

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from ai_chatbot import (
    ask_data,
    generate_business_answer
)

# Page configuration

st.set_page_config(
    page_title="ZippTo Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

st.markdown("""
<style>
    div[data-testid="stMetric"] {
        background-color: #162235;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }

    div[data-testid="stMetricLabel"] {
        color: #94A3B8;
    }

    div[data-testid="stMetricValue"] {
        color: #F1F5F9;
        font-weight: 700;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 20px;
    }

    .stTabs [data-baseweb="tab"] {
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"


# Load public aggregate data

PUBLIC_DIR = BASE_DIR / "data" / "public"

@st.cache_data
def load_data():

    orders = pd.read_csv(
        PUBLIC_DIR / "city_weekly.csv"
    )

    hourly_data = pd.read_csv(
        PUBLIC_DIR / "city_hourly.csv"
    )

    store_data = pd.read_csv(
        PUBLIC_DIR / "store_weekly.csv"
    )

    repeat_lookup = pd.read_csv(
        PUBLIC_DIR / "repeat_rate_lookup.csv",
        dtype={"weeks": str}
    )

    weekly = pd.read_csv(
        REPORT_DIR / "experiment_weekly_lift.csv"
    )

    experiment = pd.read_csv(
        REPORT_DIR / "final_experiment_profitability.csv"
    )

    return (
        orders, hourly_data, store_data,
        repeat_lookup, weekly, experiment
    )

(
    orders, hourly_data, store_data,
    repeat_lookup, weekly, experiment
) = load_data()

# Dashboard heading

st.caption(
    "Public edition: aggregate analytics only. "
    "No individual customer or order records. "
    "Store drill-down uses weekly totals."
)


st.title("🌙 ZippTo | Night Owl Analytics")

st.markdown(
    "Executive Performance & Experiment Dashboard"
)

st.caption(
    "28 September – 22 November 2026 | "
    "Delivered orders | IST timezone"
)

# Sidebar filters

st.sidebar.header("Dashboard Filters")

cities = st.sidebar.multiselect(
    "Select City",
    options=sorted(orders["city"].unique()),
    default=sorted(orders["city"].unique())
)

bands = st.sidebar.multiselect(
    "Select Hour Band",
    options=["Day", "Night"],
    default=["Day", "Night"]
)

weeks = st.sidebar.multiselect(
    "Select Experiment Week",
    options=list(range(1, 9)),
    default=list(range(1, 9))
)

groups = st.sidebar.multiselect(
    "Select Experiment Group",
    options=["control", "free_delivery"],
    default=["control", "free_delivery"]
)


# Apply filters

def apply_filters(frame):

    return frame[
        frame["city"].isin(cities)
        & frame["hour_band"].isin(bands)
        & frame["experiment_week"].isin(weeks)
        & frame["experiment_group"].isin(groups)
    ].copy()

filtered = apply_filters(orders)
filtered_hourly = apply_filters(hourly_data)
filtered_stores = apply_filters(store_data)

if filtered.empty:
    st.warning("No orders match the selected filters.")
    st.stop()


# KPI calculations

total_orders = int(filtered["delivered_orders"].sum())

gmv = filtered["gmv"].sum()

aov = gmv / total_orders

margin = filtered["contribution_margin"].sum()

margin_per_order = margin / total_orders

on_time = (
    filtered["on_time_orders"].sum()
    / total_orders * 100
)

repeat_rate = None

if "Night" in bands:

    match = repeat_lookup[
        (repeat_lookup["cities"] ==
         "|".join(sorted(cities)))
        & (repeat_lookup["groups"] ==
           "|".join(sorted(groups)))
        & (repeat_lookup["weeks"] ==
           "|".join(map(str, sorted(weeks))))
    ]

    if not match.empty:
        value = match.iloc[0]["repeat_rate"]

        if pd.notna(value):
            repeat_rate = float(value)

# KPI cards

st.subheader("Key Performance Indicators")

c1, c2, c3 = st.columns(3)

c1.metric(
    "Delivered Orders",
    f"{total_orders:,}"
)

c2.metric(
    "Gross GMV",
    f"₹{gmv / 10000000:.2f} Cr"
)

c3.metric(
    "Average Order Value",
    f"₹{aov:,.2f}"
)

c4, c5, c6 = st.columns(3)

c4.metric(
    "Contribution Margin / Order",
    f"₹{margin_per_order:,.2f}"
)

c5.metric(
    "Night Customer Repeat Rate",
    f"{repeat_rate:.2f}%"
    if repeat_rate is not None
    else "N/A"
)

c6.metric(
    "On-Time Delivery",
    f"{on_time:.2f}%"
)

st.caption(
    f"Total contribution margin: ₹{margin:,.2f}. "
    "Repeat rate is calculated within the selected period."
)

st.divider()

# Dashboard tabs

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Business Overview",
    "Unit Economics",
    "A/B Experiment",
    "Store Drill-Down",
    "AI - Ask Your Data",
    "Advanced Analytics"
])

# TAB 1: Business overview

with tab1:

    left, right = st.columns(2)

    city_orders = (
        filtered.groupby("city")
        .agg(
            total_orders=("delivered_orders", "sum"),
            gross_gmv=("gmv", "sum")
        )
        .reset_index()
    )

    with left:

        fig = px.bar(
            city_orders,
            x="city",
            y="total_orders",
            color="city",
            title="Delivered Orders by City",
            text_auto=True
        )

        st.plotly_chart(
            fig, width="stretch"
        )

    with right:

        fig = px.bar(
            city_orders,
            x="city",
            y="gross_gmv",
            color="city",
            title="Gross GMV by City"
        )

        st.plotly_chart(
            fig, width="stretch"
        )

    weekly_orders = (
        filtered.groupby([
            "experiment_week",
            "hour_band"
        ])
        ["delivered_orders"].sum()
        .reset_index(name="total_orders")
    )

    fig = px.line(
        weekly_orders,
        x="experiment_week",
        y="total_orders",
        color="hour_band",
        markers=True,
        title="Weekly Order Trends"
    )

    st.plotly_chart(
        fig, width="stretch"
    )

    hourly = (
        filtered_hourly.groupby("hour")
        ["delivered_orders"].sum()
        .reset_index(name="total_orders")
    )

    fig = px.bar(
        hourly,
        x="hour",
        y="total_orders",
        title="Orders by Hour of Day (IST)"
    )

    st.plotly_chart(
        fig, width="stretch"
    )

# TAB 2: Unit economics

with tab2:

    economics = (
        filtered.groupby([
            "city", "hour_band"
        ])
        .agg(
            orders=("delivered_orders", "sum"),
            net_revenue=("net_revenue", "sum"),
            rider_cost=(
                "rider_cost_per_order", "sum"
            ),
            packaging_cost=(
                "packaging_cost", "sum"
            ),
            store_cost=(
                "store_cost_per_order", "sum"
            ),
            contribution_margin=(
                "contribution_margin", "sum"
            )
        )
        .reset_index()
    )

    economics["margin_per_order"] = (
        economics["contribution_margin"]
        / economics["orders"]
    )

    fig = px.bar(
        economics,
        x="city",
        y="margin_per_order",
        color="hour_band",
        barmode="group",
        title="Contribution Margin per Order"
    )

    fig.add_hline(y=0)

    st.plotly_chart(
        fig, width="stretch"
    )

    costs = pd.DataFrame({
        "Component": [
            "Rider Cost",
            "Packaging Cost",
            "Store Cost"
        ],
        "Amount": [
            filtered["rider_cost_per_order"].sum(),
            filtered["packaging_cost"].sum(),
            filtered["store_cost_per_order"].sum()
        ]
    })

    fig = px.pie(
        costs,
        names="Component",
        values="Amount",
        hole=0.45,
        title="Operating Cost Breakdown"
    )

    st.plotly_chart(
        fig, width="stretch"
    )

    st.subheader("Detailed Unit Economics")

    st.dataframe(
        economics.round(2),
        width="stretch",
        hide_index=True
    )

# TAB 3: A/B experiment

with tab3:

    st.subheader("Free Delivery Experiment")

    st.caption(
        "Full eight-week experiment results. "
        "These charts are independent of sidebar filters."
    )

    e1, e2, e3 = st.columns(3)

    e1.metric("Order Frequency Lift", "+14.85%")

    e2.metric(
        "Variable Margin / User Change",
        "-30.96%"
    )

    e3.metric(
        "Week 8 Frequency Lift",
        "-0.03%"
    )

    fig = px.line(
        weekly,
        x="experiment_week",
        y="lift_pct",
        markers=True,
        title="Novelty Effect: Weekly Order Lift"
    )

    fig.add_hline(
        y=0,
        line_dash="dash"
    )

    st.plotly_chart(
        fig, width="stretch"
    )

    fig = px.bar(
        experiment,
        x="experiment_group",
        y="margin_per_order",
        color="experiment_group",
        title="Experiment Contribution Margin / Order",
        text_auto=".2f"
    )

    st.plotly_chart(
        fig, width="stretch"
    )

    st.dataframe(
        experiment.round(2),
        width="stretch",
        hide_index=True
    )

    st.warning(
        "Free delivery increases order frequency "
        "but reduces profitability. The promotional "
        "effect declines significantly over time."
    )

# TAB 4: Store drill-down

with tab4:

    st.subheader("Store-Level Performance")

    store_options = sorted(
        filtered_stores["store_id"].unique()
    )

    selected_store = st.selectbox(
        "Select Store",
        store_options
    )

    store = filtered_stores[
        filtered_stores["store_id"] == selected_store
    ]

    s1, s2, s3 = st.columns(3)

    s1.metric(
        "Store Orders",
        f"{int(store['delivered_orders'].sum()):,}"
    )

    s2.metric(
        "Store GMV",
        f"₹{store['gmv'].sum():,.2f}"
    )

    s3.metric(
        "Store Margin / Order",
        f"₹{(store['contribution_margin'].sum() / store['delivered_orders'].sum()):,.2f}"
    )

    daily = (
        store.groupby("experiment_week")
        .agg(
            orders=("delivered_orders", "sum"),
            margin=("contribution_margin", "sum")
        )
        .reset_index()
    )

    fig = px.line(
        daily,
        x="experiment_week",
        y="orders",
        markers=True,
        title="Store Weekly Orders"
    )

    st.plotly_chart(
        fig, width="stretch"
    )

    fig = px.line(
        daily,
        x="experiment_week",
        y="margin",
        title="Store Weekly Contribution Margin"
    )

    fig.add_hline(y=0)

    st.plotly_chart(
        fig, width="stretch"
    )

    st.dataframe(
        daily.round(2),
        width="stretch",
        hide_index=True
    )

# TAB 5: AI Data Assistant

with tab5:

    st.header("AI - Ask Your Data")

    st.caption("Powered by Gemini 3.5 Flash Lite and SQLite")

    st.info(
        "Ask questions about orders, profitability, "
        "experiments, refunds, repeat rates and forecasting. "
        "AI answers use aggregate analytics data. "
        "Sidebar filters do not apply to this tab."
    )

    examples = [
        "Which city has the lowest night contribution margin per order?",
        "How many night orders were delivered in each city?",
        "Compare day and night average order value.",
        "What is the night customer repeat rate?",
        "What is the four-week night demand forecast?",
        "Custom question"
    ]

    selected = st.selectbox(
        "Choose an example question",
        examples
    )

    if selected == "Custom question":
        question = st.text_area(
            "Enter your business question",
            max_chars=500
        )
    else:
        question = selected

    api_key = st.text_input(
        "Gemini API Key",
        type="password",
        help="Enter your own Gemini API key to use the assistant."
    )

    if "ai_requests" not in st.session_state:
        st.session_state.ai_requests = 0

    if "ai_last_request" not in st.session_state:
        st.session_state.ai_last_request = 0.0

    if "ai_result" not in st.session_state:
        st.session_state.ai_result = None

    st.caption(
        f"Session questions used: "
        f"{st.session_state.ai_requests}/10"
    )

    if st.button("Ask AI", type="primary"):

        st.session_state.ai_result = None

        if not question.strip():
            st.warning("Please enter a question.")

        elif not api_key.strip():
            st.warning("Please enter your Gemini API key.")

        elif st.session_state.ai_requests >= 10:
            st.warning("Session question limit reached.")

        elif time.time() - st.session_state.ai_last_request < 15:
            st.warning("Please wait 15 seconds between requests.")

        else:

            st.session_state.ai_requests += 1
            st.session_state.ai_last_request = time.time()

            try:

                with st.spinner("AI is analysing your question..."):

                    sql, results = ask_data(
                        question,
                        api_key
                    )

                    answer = generate_business_answer(
                        question,
                        results,
                        api_key
                    )

                    st.session_state.ai_result = {
                        "question": question,
                        "sql": sql,
                        "results": results,
                        "answer": answer
                    }

            except Exception:

                st.error(
                    "Unable to answer. Check your API key, "
                    "API availability or try another question."
                )

    if st.session_state.ai_result is not None:

        result = st.session_state.ai_result

        st.divider()

        st.subheader("Your Question")
        st.write(result["question"])

        st.subheader("AI Business Answer")
        st.text(result["answer"])

        with st.expander("View Generated SQL"):
            st.code(result["sql"], language="sql")

        with st.expander("View Supporting Data", expanded=True):
            st.dataframe(
                result["results"].round(4),
                width="stretch",
                hide_index=True
            )

    st.divider()

    st.caption(
        "AI-generated answers may contain errors. "
        "Verify decisions using supporting data and SQL."
    )


# TAB 6: Advanced Analytics

with tab6:

    st.header("Advanced Analytics")

    st.info(
        "Bonus analyses use the complete study dataset. "
        "Sidebar filters do not apply to this tab."
    )

    segments = pd.read_csv(
        REPORT_DIR / "bonus1_segment_analysis.csv"
    )

    tests = pd.read_csv(
        REPORT_DIR / "bonus1_statistical_tests.csv"
    )

    history = pd.read_csv(
        REPORT_DIR / "bonus2_historical_weekly.csv"
    )

    forecast = pd.read_csv(
        REPORT_DIR / "bonus2_four_week_forecast.csv"
    )

    evaluation = pd.read_csv(
        REPORT_DIR / "bonus2_model_evaluation.csv"
    )

    st.subheader("1. Day Order Cannibalization")

    night = segments.loc[
        segments["customer_segment"] == "Night Customers"
    ].iloc[0]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Night Customers",
        f"{int(night['customers']):,}"
    )

    col2.metric(
        "Day Order Change",
        f"{night['day_order_change_pct']:.2f}%"
    )

    col3.metric(
        "Paired Test P-value",
        f"{night['p_value']:.4f}"
    )

    comparison = segments.melt(
        id_vars="customer_segment",
        value_vars=[
            "pre_day_orders_per_user",
            "post_day_orders_per_user"
        ],
        var_name="Period",
        value_name="Orders per Customer"
    )

    comparison["Period"] = comparison["Period"].map({
        "pre_day_orders_per_user": "Before Launch",
        "post_day_orders_per_user": "After Launch"
    })

    fig = px.bar(
        comparison,
        x="customer_segment",
        y="Orders per Customer",
        color="Period",
        barmode="group",
        title="Day Orders per Customer: Before vs After",
        labels={"customer_segment": "Customer Segment"}
    )

    st.plotly_chart(fig, width="stretch")

    st.info(
        "No statistically significant decline in day orders "
        "among night customers (p = 0.5914). "
        "This observational comparison does not establish causality."
    )

    with st.expander("View Segment Analysis"):
        st.dataframe(
            segments.round(4),
            width="stretch",
            hide_index=True
        )

    with st.expander("View Randomized Experiment Tests"):
        st.dataframe(
            tests.round(4),
            width="stretch",
            hide_index=True
        )

        st.caption(
            "Day order change between experiment groups "
            "is not statistically significant (p = 0.1252). "
            "P-values are unadjusted for multiple testing."
        )

    st.divider()

    st.subheader("2. Four-Week Night Demand Forecast")

    best = evaluation.sort_values("MAE").iloc[0]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Four-Week Forecast",
        f"{int(forecast['forecast_orders'].sum()):,}"
    )

    col2.metric(
        "Selected Model",
        str(best["model"])
    )

    col3.metric(
        "Backtest MAPE",
        f"{best['MAPE_pct']:.2f}%"
    )

    import plotly.graph_objects as go

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=history["experiment_week"],
        y=history["night_orders"],
        mode="lines+markers",
        name="Actual Orders"
    ))

    fig.add_trace(go.Scatter(
        x=forecast["forecast_week"],
        y=forecast["approx_upper"],
        mode="lines",
        line=dict(width=0),
        showlegend=False
    ))

    fig.add_trace(go.Scatter(
        x=forecast["forecast_week"],
        y=forecast["approx_lower"],
        mode="lines",
        line=dict(width=0),
        fill="tonexty",
        fillcolor="rgba(56,189,248,0.15)",
        name="Approximate Uncertainty"
    ))

    fig.add_trace(go.Scatter(
        x=[
            int(history["experiment_week"].iloc[-1])
        ] + forecast["forecast_week"].tolist(),
        y=[
            int(history["night_orders"].iloc[-1])
        ] + forecast["forecast_orders"].tolist(),
        mode="lines+markers",
        line=dict(dash="dash"),
        name="Forecast Orders"
    ))

    fig.update_layout(
        title="Historical and Forecast Night Orders",
        xaxis_title="Experiment Week",
        yaxis_title="Night Orders",
        hovermode="x unified"
    )

    fig.update_xaxes(dtick=1)

    st.plotly_chart(fig, width="stretch")

    st.dataframe(
        forecast,
        width="stretch",
        hide_index=True
    )

    st.subheader("Forecast Model Comparison")

    fig = px.bar(
        evaluation,
        x="model",
        y="MAE",
        color="model",
        title="Rolling Backtest: Mean Absolute Error",
        labels={
            "model": "Forecast Model",
            "MAE": "Mean Absolute Error"
        }
    )

    st.plotly_chart(fig, width="stretch")

    st.dataframe(
        evaluation.round(4),
        width="stretch",
        hide_index=True
    )

    st.warning(
        "Forecast period: 23 November to 20 December 2026. "
        "Only eight historical weeks and four backtest "
        "predictions are available. Uncertainty bands "
        "are approximate, not calibrated confidence intervals."
    )


# Export filtered data

st.divider()

st.download_button(
    label="Download Aggregate Summary CSV",
    data=filtered.to_csv(index=False),
    file_name="zippto_aggregate_summary.csv",
    mime="text/csv"
)

st.caption(
    "ZippTo Night Owl | Data Analytics Project"
    " | Developed by Aniket Bhoite"
)
