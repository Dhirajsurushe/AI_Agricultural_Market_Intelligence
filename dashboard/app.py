"""Streamlit dashboard for exploring user-provided agricultural market CSVs."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.data_analysis import monthly_price_trend, overview_metrics, price_summary
from src.data_cleaning import DataValidationError, clean_market_data
from src.market_comparison import compare_markets
from src.price_forecasting import evaluate_forecast


st.set_page_config(
    page_title="Agricultural Market Intelligence",
    page_icon="🌱",
    layout="wide",
)
st.markdown(
    """
    <style>
    .stApp { background-color: #f6f9f4; }
    [data-testid="stSidebar"] { background-color: #e8f1e5; }
    h1, h2, h3 { color: #174b2b; }
    [data-testid="stMetric"] {
      background: white; border: 1px solid #dce8d9;
      padding: 14px; border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🌱 Agricultural Market Intelligence")
st.caption("Explore reported mandi prices. Upload a dataset to begin; no sample or synthetic prices are used.")

with st.sidebar:
    st.header("Data")
    uploaded_file = st.file_uploader("Upload market-price CSV", type=["csv"])
    source_name = st.text_input("Dataset source (optional)", placeholder="e.g. AGMARKNET download")
    confirmed_unit = st.text_input(
        "Verified price unit (optional)",
        placeholder="e.g. INR per quintal",
        help="Confirm this in the original dataset/source before interpreting price values.",
    )
    page = st.radio(
        "Explore",
        ["Overview", "Market Comparison", "Price Trends", "Commodity Analysis", "Forecasting"],
    )

if uploaded_file is None:
    st.info("Upload a CSV containing commodity/crop, market/mandi, and modal price columns.")
    st.markdown(
        "Optional recognized fields: state, district, date, minimum price, maximum price, arrival, and unit."
    )
    st.stop()

try:
    raw_data = pd.read_csv(uploaded_file)
    cleaned = clean_market_data(raw_data)
except (pd.errors.ParserError, UnicodeDecodeError, DataValidationError) as error:
    st.error(f"Could not load this dataset: {error}")
    st.stop()

data = cleaned.data
with st.sidebar:
    st.caption(f"Source: {source_name or 'Not specified'}")
    st.caption(f"Unit: {confirmed_unit or 'Not verified'}")
    st.caption(f"Loaded records: {len(data):,}")

with st.expander("Data quality report", expanded=False):
    st.json(cleaned.report)
    if cleaned.report["rows_with_price_range_flags"]:
        st.warning(
            "Some records have a modal price outside their reported minimum/maximum range. "
            "They are retained and flagged for review."
        )

if page == "Overview":
    st.subheader("Market overview")
    metrics = overview_metrics(data)
    cols = st.columns(4)
    cols[0].metric("Markets", f"{metrics['markets']:,}")
    cols[1].metric("Commodities", f"{metrics['commodities']:,}")
    cols[2].metric("States", f"{metrics['states']:,}")
    cols[3].metric(
        "Average modal price",
        f"{confirmed_unit + ' ' if confirmed_unit else ''}{metrics['average_modal_price']:,.2f}",
    )
    st.caption("A higher reported modal price does not necessarily mean higher farmer profit.")
    st.subheader("Highest average reported modal prices by commodity")
    st.dataframe(price_summary(data, "commodity").head(15), use_container_width=True, hide_index=True)

elif page == "Market Comparison":
    st.subheader("Compare reported prices across markets")
    commodity = st.selectbox("Commodity", sorted(data["commodity"].dropna().unique().tolist()))
    comparison_data = data.loc[data["commodity"] == commodity]
    for column in ("state", "district"):
        if column in comparison_data and comparison_data[column].nunique(dropna=True) > 1:
            options = ["All"] + sorted(comparison_data[column].dropna().unique().tolist())
            selected = st.selectbox(f"Filter by {column}", options)
            if selected != "All":
                comparison_data = comparison_data.loc[comparison_data[column] == selected]
    start_date = end_date = None
    if "date" in comparison_data and comparison_data["date"].notna().any():
        date_values = comparison_data["date"].dropna()
        date_range = st.date_input(
            "Date range",
            value=(date_values.min().date(), date_values.max().date()),
        )
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start_date = pd.Timestamp(date_range[0])
            end_date = pd.Timestamp(date_range[1]) + pd.Timedelta(days=1) - pd.Timedelta(microseconds=1)
    comparison = compare_markets(comparison_data, commodity, start_date, end_date)
    if comparison.empty:
        st.info("No records match these filters.")
    else:
        st.bar_chart(comparison.set_index("market")["average_modal_price"])
        st.dataframe(comparison, use_container_width=True, hide_index=True)

elif page == "Price Trends":
    st.subheader("Historical price trends")
    if "date" not in data:
        st.warning("This dataset has no date column, so historical trend analysis is unavailable.")
    else:
        commodity = st.selectbox("Commodity", sorted(data["commodity"].dropna().unique().tolist()))
        trend_data = data.loc[data["commodity"] == commodity]
        try:
            trend = monthly_price_trend(trend_data)
            st.line_chart(trend.set_index("month")["average_modal_price"])
            st.dataframe(trend, use_container_width=True, hide_index=True)
        except DataValidationError as error:
            st.warning(str(error))

elif page == "Commodity Analysis":
    st.subheader("Commodity price summaries")
    summary = price_summary(data, "commodity")
    st.bar_chart(summary.set_index("commodity")[["minimum_modal_price", "average_modal_price", "maximum_modal_price"]])
    st.dataframe(summary, use_container_width=True, hide_index=True)

else:
    st.subheader("Experimental price forecasting")
    st.warning(
        "Forecasts are experimental estimates, not guaranteed future prices. "
        "Evaluation is one-step-ahead on a chronological holdout."
    )
    commodity = st.selectbox("Commodity", sorted(data["commodity"].dropna().unique().tolist()))
    forecast_data = data.loc[data["commodity"] == commodity]
    for column in ("state", "district", "market"):
        if column in forecast_data and forecast_data[column].nunique(dropna=True) > 1:
            options = ["All"] + sorted(forecast_data[column].dropna().unique().tolist())
            selected = st.selectbox(f"{column.title()}", options)
            if selected != "All":
                forecast_data = forecast_data.loc[forecast_data[column] == selected]
    if st.button("Evaluate experimental model"):
        try:
            result = evaluate_forecast(forecast_data)
            m1, m2, m3 = st.columns(3)
            m1.metric("MAE", f"{result.mae:,.2f}")
            m2.metric("RMSE", f"{result.rmse:,.2f}")
            m3.metric("Train / test observations", f"{result.train_observations} / {result.test_observations}")
            st.line_chart(result.predictions.set_index("date")[["actual_price", "predicted_price"]])
            st.dataframe(result.predictions, use_container_width=True, hide_index=True)
            st.caption("The held-out predictions are one-step-ahead estimates using prior observed prices.")
        except DataValidationError as error:
            st.warning(str(error))

st.download_button(
    "Download cleaned CSV",
    data=data.to_csv(index=False).encode("utf-8"),
    file_name="cleaned_market_prices.csv",
    mime="text/csv",
)
