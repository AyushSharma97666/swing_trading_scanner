# 📈 Smart Trading Platform

A Streamlit-based stock trading and portfolio monitoring platform for Indian (NSE) equities.

## Features

- **Dashboard** – Portfolio performance and market insights
- **Trading** – Place and manage buy/sell orders, review holdings
- **Fund Statement** – Track fund flow and cash movement
- **Top 5 Stocks** – Auto-generated charts for top-performing stocks
- **IPO Stocks & Upcoming IPOs** – Charts and tracking for new listings
- **Sector Indices** – Sector-wise market performance
- **Stock Analytics** – Financial statement analysis per stock

## Tech Stack

- Python + [Streamlit](https://streamlit.io) (multi-page app)
- `yfinance` for market data
- `pandas` / `numpy` for data processing
- `mplfinance` / `plotly` for charting
- Excel (`.xlsx`) files as a lightweight local database (`Database/`)

## Project Structure

```
Main.py              # App entry point (Home page)
pages/                # Streamlit pages (Dashboard, Trading, IPOs, etc.)
pages/utils/          # Shared helpers (stock price, financials, chart generation)
Database/             # Local Excel data store
Tickers/              # NSE ticker list (Nifty 500)
Charts_Top5Stocks/    # Generated chart images
logs/                 # App logs
```

## Getting Started

```bash
pip install -r requirments.txt
streamlit run Main.py
```
