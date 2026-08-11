

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

import logging
import os

from datetime import datetime

import pages.utils.stock_utils as stock_utils

# ==========================================================
# LOGGER SETUP
# ==========================================================

if not os.path.exists("logs"):
    os.makedirs("logs")

log_filename = (
    f"logs/stock_dashboard_"
    f"{datetime.now().strftime('%Y%m%d')}.log"
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(log_filename),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

logger.info("Application Started")

# ==========================================================
# PAGE CONFIG
# ==========================================================

st.set_page_config(
    page_title="Stock Analysis Dashboard",
    page_icon="📈",
    layout="wide"
)

# ==========================================================
# TITLE
# ==========================================================

st.title("📈 Stock Analysis Dashboard")

# ==========================================================
# USER INPUT
# ==========================================================

def main():
    ticker_input = st.text_input(
        "Enter NSE Stock Ticker",
        value="TATATECH.NS"
    )

    logger.info(f"User entered ticker: {ticker_input}")

    if not ticker_input:
        return

    try:
        logger.info(f"Fetching stock data for: {ticker_input}")

        stock = stock_utils.fetch_ticker(ticker_input)
        info = stock_utils.get_company_info(stock)

        # Header and basic metrics
        st.header(f"🏢 {info.get('company_name')}")

        col1, col2, col3 = st.columns(3)

        col1.metric("Current Price", info.get("current_price"))
        col2.metric("52W High", info.get("fifty_two_high"))
        col3.metric("52W Low", info.get("fifty_two_low"))

        st.subheader("📄 Company Summary")
        st.write(info.get("description"))

        screener_symbol = ticker_input.split(".")[0]
        url = f"https://www.screener.in/company/{screener_symbol}/"
        st.markdown("### 🔗 Screener Link")
        st.write(url)

        # st.subheader("🏭 Company Details")
        # details_df = pd.DataFrame({
        #     "Field": ["Sector", "Industry", "Country", "Employees", "Website"],
        #     "Value": [
        #         info.get("sector"),
        #         info.get("industry"),
        #         info.get("country"),
        #         info.get("employees"),
        #         info.get("website"),
        #     ],
        # })

        # st.dataframe(details_df, width="stretch")

        # Financials
        df_year = stock_utils.get_yearly_results(screener_symbol)
        df_quarter = stock_utils.get_quarterly_results(screener_symbol)
        

        if df_year is None or df_quarter is None:
            logger.warning("Financial data not available")
            st.error("Financial data not available.")
        else:
            df_summary = df_year.set_index("Years").T
            df_summary.index.name = "Metrics"

            df_quarter_summary= df_quarter.set_index('Particulars').T
            df_quarter_summary.index.name = "Year"
            

            # st.subheader("📋 Financial Data")
            # st.dataframe(df_summary, width="stretch")

            revenue_cagr, profit_cagr = stock_utils.calculate_cagr(df_summary)

            # st.subheader("📌 Financial Metrics")
            # col1, col2 = st.columns(2)
            # col1.metric(label="Revenue CAGR", value=(f"{revenue_cagr:.2f}%" if revenue_cagr is not None else "N/A"))
            # col2.metric(label="Profit CAGR", value=(f"{profit_cagr:.2f}%" if profit_cagr is not None else "N/A"))

            # Charts
            st.subheader("📊 Financial Trend Analysis")
            st.subheader("Year-Wise-Financial Trend")
            chart_option = st.selectbox("Select Chart", ["Gross Revenue", "Net Profit", "Profit Margin %"])

            if chart_option == "Gross Revenue":
                fig = px.line(df_summary, x=df_summary.index, y="Sales", markers=True, title="Gross Revenue Trend", color_discrete_sequence=["yellow"])
            elif chart_option == "Net Profit":
                fig = px.line(df_summary, x=df_summary.index, y="Net Profit", markers=True, title="Net Profit Trend", color_discrete_sequence=["yellow"])
            # else:
            #     fig = px.bar(df_summary, x=df_summary.index, y="Profit Margin %", title="Profit Margin Trend", color_discrete_sequence=["yellow"])

            fig.update_layout(height=600, xaxis_title="Year", yaxis_title=chart_option)
            st.plotly_chart(fig, width="stretch")



            st.subheader("Quarter-Wise-Financial Trend")
            chart_option_quater = st.selectbox("Select Chart", ["Gross Revenue", "Net Profit"], key="Quarter_Chart")

            if chart_option_quater == "Gross Revenue":
                fig_quarter = px.line(df_quarter_summary, x=df_quarter_summary.index, y="Sales", markers=True, title="Gross Revenue Trend", color_discrete_sequence=["yellow"], text="Sales")
            elif chart_option_quater == "Net Profit":
                fig_quarter = px.line(df_quarter_summary, x=df_quarter_summary.index, y="Net Profit", markers=True, title="Net Profit Trend", color_discrete_sequence=["yellow"], text="Net Profit")

            fig_quarter.update_traces(mode="lines+markers+text", textposition="top center", textfont=dict(size=11))
            fig_quarter.update_layout(height=600, xaxis_title="Quarter", yaxis_title=chart_option_quater)
            st.plotly_chart(fig_quarter, width="stretch")

        # Historical price
        st.subheader("📈 Stock Price Chart")
        period_option = st.selectbox("Select Time Period", ["1mo", "3mo", "6mo", "1y", "3y", "5y"])
        hist = stock_utils.get_history(stock, period=period_option)

        if hist is not None and not hist.empty:
            price_fig = go.Figure()
            price_fig.add_trace(go.Scatter(x=hist.index, y=hist["Close"], mode="lines", name="Close Price", line=dict(color="yellow")))
            price_fig.update_layout(title=f"{ticker_input} Price Chart", xaxis_title="Date", yaxis_title="Price", height=600)
            st.plotly_chart(price_fig, width="stretch")
        else:
            st.warning("Historical price data not available.")

    except Exception as e:
        logger.exception(f"Error while processing {ticker_input}")
        st.error(f"Error Fetching Data: {e}")


if __name__ == "__main__":
    main()

    
# ==========================================================
# FOOTER
# ==========================================================

st.markdown("---")

st.caption(
    "Built Using Streamlit + Yahoo Finance"
)

logger.info(f"Application Finished \n \n{'#'*50}")

