import yfinance as yf
import pandas as pd
import logging
import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


def fetch_ticker(ticker: str):
    """Return a yfinance Ticker object for the given ticker."""
    return yf.Ticker(ticker)


def get_company_info(stock):
    """Extract commonly used company info from a yf.Ticker object.

    Returns a dict with keys used by the Streamlit page.
    """
    info = {}
    try:
        meta = stock.info or {}
    except Exception:
        meta = {}

    info["company_name"] = meta.get("longName", "N/A")
    info["sector"] = meta.get("sector", "N/A")
    info["industry"] = meta.get("industry", "N/A")
    info["website"] = meta.get("website", "N/A")
    info["country"] = meta.get("country", "N/A")
    info["employees"] = meta.get("fullTimeEmployees", "N/A")
    info["description"] = meta.get("longBusinessSummary", "N/A")
    info["current_price"] = meta.get("currentPrice", "N/A")
    info["fifty_two_high"] = meta.get("fiftyTwoWeekHigh", "N/A")
    info["fifty_two_low"] = meta.get("fiftyTwoWeekLow", "N/A")

    return info


def get_financial_df(stock):
    """Return a cleaned dataframe with yearly revenue, net profit and margin.

    Returns None if financials are not available or cannot be parsed.
    """
    try:
        financials = stock.financials
    except Exception as e:
        logger.exception("Error fetching financials: %s", e)
        return None

    if financials is None or financials.empty:
        return None

    # Try to safely extract revenue and net income rows
    try:
        revenue = financials.loc["Total Revenue"]
        net_income = financials.loc["Net Income"]
    except Exception:
        # If expected rows are missing, return None
        return None

    profit_margin = (net_income / revenue) * 100

    df = pd.DataFrame({
        "Year": revenue.index.strftime("%Y"),
        "Gross Revenue": revenue.values,
        "Net Profit": net_income.values,
        "Profit Margin %": profit_margin.values,
    })

    df = df.dropna()

    if df.empty:
        return None

    return df


def calculate_cagr(df):
    """Calculate revenue and profit CAGR from the financial dataframe.

    Returns (revenue_cagr, profit_cagr) in percent or (None, None)
    when not enough data is available.
    """
    if df is None or len(df) < 2:
        return None, None

    try:
        start_revenue = df.iloc[-1]["Sales"]
        end_revenue = df.iloc[0]["Sales"]
        start_profit = df.iloc[-1]["Net Profit"]
        end_profit = df.iloc[0]["Net Profit"]
        years = len(df) - 1

        revenue_cagr = (((end_revenue / start_revenue) ** (1 / years)) - 1) * 100
        profit_cagr = (((end_profit / start_profit) ** (1 / years)) - 1) * 100
    except Exception:
        return None, None

    return revenue_cagr, profit_cagr


def get_history(stock, period: str = "1y"):
    """Return historical price data for the given period."""
    try:
        return stock.history(period=period)
    except Exception as e:
        logger.exception("Error fetching history: %s", e)
        return None
    

def get_quarterly_results(stock):

    # ------------------------------------------------------
    # URL
    # ------------------------------------------------------

    url = f"https://www.screener.in/company/{stock}/consolidated/"

    # ------------------------------------------------------
    # HEADERS
    # ------------------------------------------------------
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }

    # ------------------------------------------------------
    # REQUEST PAGE
    # ------------------------------------------------------
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print("Failed to load page")
        return pd.DataFrame()

    # ------------------------------------------------------
    # PARSE HTML
    # ------------------------------------------------------
    soup = BeautifulSoup(response.text, "lxml")

    # ------------------------------------------------------
    # FIND QUARTERLY RESULTS SECTION
    # ------------------------------------------------------
    section = soup.find("section", {"id": "quarters"})

    if not section:
        print("Quarterly section not found")
        return pd.DataFrame()

    # ------------------------------------------------------
    # FIND TABLE
    # ------------------------------------------------------
    table = section.find("table")

    if table is None:
        print("Table not found")
        return pd.DataFrame()

    # ------------------------------------------------------
    # EXTRACT HEADERS
    # ------------------------------------------------------
    headers_row = table.find("thead").find_all("th")

    columns = []

    for th in headers_row:
        text = th.get_text(strip=True)

        if text == "":
            text = "Particulars"

        columns.append(text)

    # ------------------------------------------------------
    # EXTRACT TABLE DATA
    # ------------------------------------------------------
    rows_data = []

    tbody = table.find("tbody")

    rows = tbody.find_all("tr")

    for row in rows:

        cols = row.find_all("td")

        row_data = []

        for col in cols:

            text = col.get_text(" ", strip=True)

            # remove +
            text = text.replace("+", "").strip()

            row_data.append(text)

        # skip empty rows
        if len(row_data) > 1:
            rows_data.append(row_data)

    # ------------------------------------------------------
    # CREATE DATAFRAME
    # ------------------------------------------------------
    df = pd.DataFrame(rows_data, columns=columns)

    return df

def get_yearly_results(stock):

    # ------------------------------------------------------
    # URL
    # ------------------------------------------------------

    url = f"https://www.screener.in/company/{stock}/consolidated/"

    # ------------------------------------------------------
    # HEADERS
    # ------------------------------------------------------
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }

    # ------------------------------------------------------
    # REQUEST PAGE
    # ------------------------------------------------------
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print("Failed to load page")
        return pd.DataFrame()

    # ------------------------------------------------------
    # PARSE HTML
    # ------------------------------------------------------
    soup = BeautifulSoup(response.text, "lxml")

    # ------------------------------------------------------
    # FIND QUARTERLY RESULTS SECTION
    # ------------------------------------------------------
    section = soup.find("section", {"id": "profit-loss"})

    if not section:
        print("profit-loss section not found")
        return pd.DataFrame()

    # ------------------------------------------------------
    # FIND TABLE
    # ------------------------------------------------------
    table = section.find("table")

    if table is None:
        print("Table not found")
        return pd.DataFrame()

    # ------------------------------------------------------
    # EXTRACT HEADERS
    # ------------------------------------------------------
    headers_row = table.find("thead").find_all("th")

    columns = []

    for th in headers_row:
        text = th.get_text(strip=True)

        if text == "":
            text = "Years"

        columns.append(text)

    # ------------------------------------------------------
    # EXTRACT TABLE DATA
    # ------------------------------------------------------
    rows_data = []

    tbody = table.find("tbody")

    rows = tbody.find_all("tr")

    for row in rows:

        cols = row.find_all("td")

        row_data = []

        for col in cols:

            text = col.get_text(" ", strip=True)

            # remove +
            text = text.replace("+", "").strip()

            row_data.append(text)

        # skip empty rows
        if len(row_data) > 1:
            rows_data.append(row_data)

    # ------------------------------------------------------
    # CREATE DATAFRAME
    # ------------------------------------------------------
    df = pd.DataFrame(rows_data, columns=columns)

    return df


# ==========================================================
# USAGE
# ==========================================================

url = "https://www.screener.in/company/HBLENGINE/consolidated/"

df = get_quarterly_results(url)

print(df)