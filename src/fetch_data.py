"""
fetch_data.py
Pulls daily OHLCV (Open, High, Low, Close, Volume) data for a single
stock ticker via yfinance, for use in the indicator dashboard.
"""
import io
import requests

import pandas as pd
import yfinance as yf
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

DEFAULT_TICKER = "AAPL"
DEFAULT_START = "2019-01-01"
DEFAULT_END = "2026-07-28"


def fetch_ohlcv(ticker=DEFAULT_TICKER, start=DEFAULT_START, end=DEFAULT_END):
    """
    Download OHLCV data for a single ticker.
    Returns a DataFrame with columns: Open, High, Low, Close, Volume.
    """
    print(f"Fetching OHLCV data for {ticker}...")
    df = yf.download(ticker, start=start, end=end, auto_adjust=True)

    # yfinance sometimes returns MultiIndex columns for single tickers now
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df[["Open", "High", "Low", "Close", "Volume"]].dropna()
    return df


def save_ohlcv(df, ticker):
    DATA_DIR.mkdir(exist_ok=True)
    out_path = DATA_DIR / f"{ticker}_ohlcv.csv"
    df.to_csv(out_path)
    print(f"Saved {ticker} OHLCV data to {out_path}")


def get_sp500_tickers():
    url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
    headers = {"User-Agent": "Mozilla/5.0 (compatible; research script)"}

    resp = requests.get(url, headers=headers)
    resp.raise_for_status()

    tables = pd.read_html(io.StringIO(resp.text))
    sp500_table = tables[0]
    tickers = sp500_table["Symbol"].tolist()
    tickers = [t.replace(".", "-") for t in tickers]
    return sorted(tickers)


def main():
    df = fetch_ohlcv()
    save_ohlcv(df, DEFAULT_TICKER)
    print(df.tail())


if __name__ == "__main__":
    main()