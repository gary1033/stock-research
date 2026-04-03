"""Unified data fetcher for Taiwan stocks using FinMind API."""

import os
import json
import pandas as pd
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

FINMIND_TOKEN = os.getenv("FINMIND_TOKEN", "")
FINMIND_API = "https://api.finmindtrade.com/api/v4/data"

# Stock name mapping (common tickers)
STOCK_NAMES = {
    "2344": "華邦電子",
    "1303": "南亞塑膠",
    "2330": "台積電",
    "2317": "鴻海",
    "2454": "聯發科",
}


def _finmind_request(dataset: str, ticker: str, start_date: str, end_date: str = None) -> pd.DataFrame:
    """Generic FinMind API request."""
    params = {
        "dataset": dataset,
        "data_id": ticker,
        "start_date": start_date,
        "token": FINMIND_TOKEN,
    }
    if end_date:
        params["end_date"] = end_date
    resp = requests.get(FINMIND_API, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    if data.get("status") != 200:
        raise ValueError(f"FinMind error for {dataset}: {data.get('msg', 'unknown')}")
    return pd.DataFrame(data["data"])


def fetch_price_data(ticker: str, period_days: int = 150) -> pd.DataFrame:
    """Fetch daily OHLCV data from FinMind TaiwanStockPrice."""
    end = datetime.now()
    start = end - timedelta(days=period_days)
    df = _finmind_request(
        "TaiwanStockPrice", ticker,
        start.strftime("%Y-%m-%d"),
        end.strftime("%Y-%m-%d"),
    )
    if df.empty:
        raise ValueError(f"No price data for {ticker}")

    # Rename columns to standard OHLCV format
    df = df.rename(columns={
        "date": "Date",
        "open": "Open",
        "max": "High",
        "min": "Low",
        "close": "Close",
        "Trading_Volume": "Volume",
    })

    # Convert types
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.set_index("Date")
    for col in ["Open", "High", "Low", "Close"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["Volume"] = pd.to_numeric(df["Volume"], errors="coerce")

    return df[["Open", "High", "Low", "Close", "Volume"]].dropna()


def fetch_stock_info(ticker: str) -> dict:
    """Fetch basic stock info from FinMind."""
    info = {
        "name": STOCK_NAMES.get(ticker, ticker),
        "sector": "",
        "industry": "",
        "market_cap": 0,
        "pe_ratio": None,
        "forward_pe": None,
        "pb_ratio": None,
        "dividend_yield": None,
        "52w_high": None,
        "52w_low": None,
        "currency": "TWD",
        "exchange": "TWSE",
        "description": "",
    }

    # Get stock description from FinMind
    try:
        params = {
            "dataset": "TaiwanStockInfo",
            "token": FINMIND_TOKEN,
        }
        resp = requests.get(FINMIND_API, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        if data.get("status") == 200:
            stock_info_df = pd.DataFrame(data["data"])
            match = stock_info_df[stock_info_df["stock_id"] == ticker]
            if not match.empty:
                row = match.iloc[0]
                info["name"] = row.get("stock_name", info["name"])
                info["industry"] = row.get("industry_category", "")
                info["sector"] = row.get("type", "")
    except Exception as e:
        print(f"Warning: stock info fetch failed: {e}")

    # Get PER/PBR
    try:
        per_df = fetch_per_pbr(ticker, days=30)
        if not per_df.empty:
            latest = per_df.sort_values("date").iloc[-1]
            info["pe_ratio"] = float(latest["PER"]) if pd.notna(latest.get("PER")) else None
            info["pb_ratio"] = float(latest["PBR"]) if pd.notna(latest.get("PBR")) else None
    except Exception:
        pass

    # Calculate 52-week range from price data
    try:
        end = datetime.now()
        start = end - timedelta(days=365)
        yearly_df = _finmind_request(
            "TaiwanStockPrice", ticker,
            start.strftime("%Y-%m-%d"),
            end.strftime("%Y-%m-%d"),
        )
        if not yearly_df.empty:
            yearly_df["max"] = pd.to_numeric(yearly_df["max"], errors="coerce")
            yearly_df["min"] = pd.to_numeric(yearly_df["min"], errors="coerce")
            info["52w_high"] = float(yearly_df["max"].max())
            info["52w_low"] = float(yearly_df["min"].min())
    except Exception:
        pass

    # Get dividend yield
    try:
        div_df = _finmind_request(
            "TaiwanStockDividend", ticker,
            (datetime.now() - timedelta(days=730)).strftime("%Y-%m-%d"),
        )
        if not div_df.empty and "CashEarningsDistribution" in div_df.columns:
            latest_div = pd.to_numeric(div_df["CashEarningsDistribution"], errors="coerce").sum()
            if info.get("pe_ratio"):
                # Rough estimate
                info["dividend_yield"] = None  # Will compute from price
    except Exception:
        pass

    return info


def fetch_monthly_revenue(ticker: str, months: int = 12) -> pd.DataFrame:
    """Fetch monthly revenue from FinMind."""
    start = (datetime.now() - timedelta(days=months * 35)).strftime("%Y-%m-%d")
    df = _finmind_request("TaiwanStockMonthRevenue", ticker, start)
    if df.empty:
        return df
    for col in ["revenue", "revenue_month", "revenue_year"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def fetch_institutional_investors(ticker: str, days: int = 60) -> pd.DataFrame:
    """Fetch institutional investor buy/sell data."""
    start = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    return _finmind_request("TaiwanStockInstitutionalInvestorsBuySell", ticker, start)


def fetch_shareholding(ticker: str) -> pd.DataFrame:
    """Fetch shareholding distribution (大戶持股)."""
    start = (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d")
    return _finmind_request("TaiwanStockHoldingSharesPer", ticker, start)


def fetch_margin_trading(ticker: str, days: int = 60) -> pd.DataFrame:
    """Fetch margin purchase / short sale data."""
    start = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    return _finmind_request("TaiwanStockMarginPurchaseShortSale", ticker, start)


def fetch_per_pbr(ticker: str, days: int = 60) -> pd.DataFrame:
    """Fetch PE ratio and PBR from FinMind."""
    start = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    return _finmind_request("TaiwanStockPER", ticker, start)


def fetch_all(ticker: str) -> dict:
    """Fetch all data for a ticker and return as dict."""
    price_df = fetch_price_data(ticker)
    info = fetch_stock_info(ticker)

    result = {
        "ticker": ticker,
        "info": info,
        "price": price_df.reset_index().to_dict(orient="records"),
        "latest_price": float(price_df["Close"].iloc[-1]),
        "latest_date": str(price_df.index[-1].date()),
    }

    # FinMind data (best-effort)
    for name, func in [
        ("monthly_revenue", lambda: fetch_monthly_revenue(ticker)),
        ("institutional", lambda: fetch_institutional_investors(ticker)),
        ("shareholding", lambda: fetch_shareholding(ticker)),
        ("margin", lambda: fetch_margin_trading(ticker)),
        ("per_pbr", lambda: fetch_per_pbr(ticker)),
    ]:
        try:
            df = func()
            result[name] = df.to_dict(orient="records") if not df.empty else []
        except Exception as e:
            result[name] = []
            print(f"Warning: {name} fetch failed: {e}")

    return result


if __name__ == "__main__":
    import sys
    ticker = sys.argv[1] if len(sys.argv) > 1 else "2344"
    data = fetch_all(ticker)
    os.makedirs(f"output/{ticker}", exist_ok=True)
    with open(f"output/{ticker}/data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, default=str, indent=2)
    print(f"Data saved to output/{ticker}/data.json")
    print(f"Latest price: {data['latest_price']} on {data['latest_date']}")
    print(f"Revenue records: {len(data.get('monthly_revenue', []))}")
    print(f"Institutional records: {len(data.get('institutional', []))}")
