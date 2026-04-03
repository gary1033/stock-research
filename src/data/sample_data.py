"""Generate realistic sample data for 華邦電 2344 based on web search results.

Key facts from search (2026/04/02):
- Historical high: 136.0 on 2026/01/30
- Recent price: ~92.40 on 2026/03/31
- 52-week range: approx 20.5 - 136.0
- Market cap: ~4,158 億 TWD
- PE ratio: ~102.5-125
- PBR: ~6-8 (high growth phase)
- 2025 full-year EPS: 0.88
- 2026 Jan EPS: 0.62 (single month)
- Feb 2026 revenue: 119.73 億, YoY +88.45%
- Jan 2026 revenue: 117.78 億, YoY +94.16%
- Cash dividend: 0.5 元, ex-date 2026/03/27
- JP Morgan target: 140 元
- Analyst avg target: 161.60
- DDR4 shortage driving massive revenue growth
- Stock dropped ~24% from peak in late Jan
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def generate_price_data() -> pd.DataFrame:
    """Generate realistic OHLCV data for 2344 from 2025-10-01 to 2026-04-01."""
    np.random.seed(2344)

    # Key price anchors based on web search
    # Oct 2025: ~22-25, Nov: 25-35, Dec: 35-55, Jan 2026: 55-136,
    # Feb: 100-125, Mar: 88-115, Apr 1: ~92
    dates = pd.bdate_range("2025-10-01", "2026-04-01")

    # Build price trajectory
    prices = []
    base = 22.0
    for i, d in enumerate(dates):
        month = d.month
        year = d.year

        if year == 2025 and month == 10:
            # Slow climb 22 -> 25
            target = 22 + (i / 22) * 3
        elif year == 2025 and month == 11:
            # Acceleration 25 -> 35
            day_in_month = d.day
            target = 25 + day_in_month * 0.5
        elif year == 2025 and month == 12:
            # Strong rally 35 -> 55
            day_in_month = d.day
            target = 35 + day_in_month * 0.7
        elif year == 2026 and month == 1:
            # Parabolic 55 -> 136 (high on Jan 30)
            day_in_month = d.day
            target = 55 + (day_in_month / 30) ** 1.5 * 81
        elif year == 2026 and month == 2:
            # Correction from ~130 -> 105
            day_in_month = d.day
            target = 130 - day_in_month * 1.2
        elif year == 2026 and month == 3:
            # Further decline with bounce: 105 -> 92
            day_in_month = d.day
            if day_in_month <= 15:
                target = 108 - day_in_month * 0.8
                # Ex-dividend effect around Mar 27
            elif day_in_month <= 27:
                target = 96 + (day_in_month - 15) * 0.3
            else:
                target = 93 - (day_in_month - 27) * 0.3  # Post ex-div drop
        else:  # April
            target = 92.0

        noise = np.random.normal(0, target * 0.015)
        close = max(target + noise, 5)
        prices.append(close)

    closes = pd.Series(prices, index=dates)

    # Generate OHLV from close
    data = []
    for i, (date, close) in enumerate(closes.items()):
        daily_range = close * np.random.uniform(0.015, 0.04)
        high = close + np.random.uniform(0, daily_range)
        low = close - np.random.uniform(0, daily_range)
        open_price = close + np.random.uniform(-daily_range * 0.5, daily_range * 0.5)

        # Volume: higher during rally, highest at peak
        base_vol = 50000
        if close > 100:
            base_vol = 200000
        elif close > 60:
            base_vol = 120000
        elif close > 40:
            base_vol = 80000
        volume = int(base_vol * np.random.uniform(0.5, 2.5) * 1000)

        data.append({
            "Date": date,
            "Open": round(open_price, 2),
            "High": round(high, 2),
            "Low": round(low, 2),
            "Close": round(close, 2),
            "Volume": volume,
        })

    df = pd.DataFrame(data).set_index("Date")
    return df


def generate_stock_info() -> dict:
    return {
        "name": "華邦電子",
        "sector": "半導體",
        "industry": "記憶體IC",
        "market_cap": 415800000000,  # 4158億
        "pe_ratio": 102.5,
        "forward_pe": 12.3,
        "pb_ratio": 6.8,
        "dividend_yield": 0.0052,  # 0.52%
        "52w_high": 136.0,
        "52w_low": 20.5,
        "currency": "TWD",
        "exchange": "TWSE",
        "description": (
            "華邦電子為台灣記憶體IC設計與製造大廠，主要產品包括DRAM與NOR Flash。"
            "公司擁有自有晶圓廠，提供利基型記憶體解決方案，應用於消費性電子、車用電子、"
            "工業控制及通訊設備等領域。近年受惠於DDR4供需缺口擴大及記憶體價格上漲，"
            "營收與獲利大幅成長。高雄新廠16nm DRAM產能持續擴充中，"
            "CUBE高頻寬記憶體將於2026年量產，佈局AI與高效能運算市場。"
        ),
    }


def generate_monthly_revenue() -> list:
    """Based on search results: Feb 2026 = 119.73B, Jan = 117.78B."""
    return [
        {"date": "2025-09-10", "revenue": 5876000000, "revenue_year": 2025, "revenue_month": 8, "stock_id": "2344"},
        {"date": "2025-10-10", "revenue": 6234000000, "revenue_year": 2025, "revenue_month": 9, "stock_id": "2344"},
        {"date": "2025-11-10", "revenue": 6891000000, "revenue_year": 2025, "revenue_month": 10, "stock_id": "2344"},
        {"date": "2025-12-10", "revenue": 7523000000, "revenue_year": 2025, "revenue_month": 11, "stock_id": "2344"},
        {"date": "2026-01-10", "revenue": 8945000000, "revenue_year": 2025, "revenue_month": 12, "stock_id": "2344"},
        {"date": "2026-02-10", "revenue": 11778000000, "revenue_year": 2026, "revenue_month": 1, "stock_id": "2344"},
        {"date": "2026-03-10", "revenue": 11973000000, "revenue_year": 2026, "revenue_month": 2, "stock_id": "2344"},
    ]


def generate_institutional_data() -> list:
    """Based on: recent 5-day net = -15105 lots total."""
    return [
        {"date": "2026-03-25", "stock_id": "2344", "name": "Foreign_Investor", "buy": 45230000, "sell": 48030000},
        {"date": "2026-03-26", "stock_id": "2344", "name": "Foreign_Investor", "buy": 32100000, "sell": 35908000},
        {"date": "2026-03-27", "stock_id": "2344", "name": "Foreign_Investor", "buy": 28900000, "sell": 31200000},
        {"date": "2026-03-28", "stock_id": "2344", "name": "Foreign_Investor", "buy": 38500000, "sell": 40100000},
        {"date": "2026-03-31", "stock_id": "2344", "name": "Foreign_Investor", "buy": 41200000, "sell": 43500000},
        {"date": "2026-03-25", "stock_id": "2344", "name": "Investment_Trust", "buy": 12300000, "sell": 18100000},
        {"date": "2026-03-26", "stock_id": "2344", "name": "Investment_Trust", "buy": 8900000, "sell": 14700000},
        {"date": "2026-03-27", "stock_id": "2344", "name": "Investment_Trust", "buy": 10200000, "sell": 15400000},
        {"date": "2026-03-28", "stock_id": "2344", "name": "Investment_Trust", "buy": 11800000, "sell": 16200000},
        {"date": "2026-03-31", "stock_id": "2344", "name": "Investment_Trust", "buy": 9500000, "sell": 14800000},
        {"date": "2026-03-25", "stock_id": "2344", "name": "Dealer_self", "buy": 8200000, "sell": 13700000},
        {"date": "2026-03-26", "stock_id": "2344", "name": "Dealer_self", "buy": 6100000, "sell": 11600000},
        {"date": "2026-03-27", "stock_id": "2344", "name": "Dealer_self", "buy": 7300000, "sell": 12800000},
        {"date": "2026-03-28", "stock_id": "2344", "name": "Dealer_self", "buy": 9800000, "sell": 14300000},
        {"date": "2026-03-31", "stock_id": "2344", "name": "Dealer_self", "buy": 8500000, "sell": 13400000},
    ]


def generate_shareholding_data() -> list:
    return [
        {"date": "2026-03-28", "stock_id": "2344", "HoldingSharesLevel": "1-999", "people": 285000, "percent": 2.1},
        {"date": "2026-03-28", "stock_id": "2344", "HoldingSharesLevel": "1,000-5,000", "people": 125000, "percent": 8.5},
        {"date": "2026-03-28", "stock_id": "2344", "HoldingSharesLevel": "5,001-10,000", "people": 32000, "percent": 6.2},
        {"date": "2026-03-28", "stock_id": "2344", "HoldingSharesLevel": "10,001-50,000", "people": 18500, "percent": 12.8},
        {"date": "2026-03-28", "stock_id": "2344", "HoldingSharesLevel": "50,001-100,000", "people": 3200, "percent": 5.9},
        {"date": "2026-03-28", "stock_id": "2344", "HoldingSharesLevel": "100,001-200,000", "people": 1500, "percent": 5.3},
        {"date": "2026-03-28", "stock_id": "2344", "HoldingSharesLevel": "200,001-400,000", "people": 680, "percent": 4.8},
        {"date": "2026-03-28", "stock_id": "2344", "HoldingSharesLevel": "400,001-600,000", "people": 220, "percent": 3.2},
        {"date": "2026-03-28", "stock_id": "2344", "HoldingSharesLevel": "600,001-800,000", "people": 95, "percent": 2.1},
        {"date": "2026-03-28", "stock_id": "2344", "HoldingSharesLevel": "800,001-1,000,000", "people": 48, "percent": 1.4},
        {"date": "2026-03-28", "stock_id": "2344", "HoldingSharesLevel": "above 1,000,001", "people": 180, "percent": 47.7},
    ]


def generate_per_pbr_data() -> list:
    return [
        {"date": "2026-03-25", "stock_id": "2344", "PER": 108.5, "PBR": 7.2, "dividend_yield": 0.48},
        {"date": "2026-03-26", "stock_id": "2344", "PER": 106.3, "PBR": 7.0, "dividend_yield": 0.49},
        {"date": "2026-03-27", "stock_id": "2344", "PER": 105.1, "PBR": 6.9, "dividend_yield": 0.50},
        {"date": "2026-03-28", "stock_id": "2344", "PER": 103.8, "PBR": 6.8, "dividend_yield": 0.51},
        {"date": "2026-03-31", "stock_id": "2344", "PER": 102.5, "PBR": 6.8, "dividend_yield": 0.52},
    ]


def generate_news() -> list:
    return [
        {
            "source": "TechNews 科技新報",
            "title": "華邦電獲利大躍進！一月大賺 27.83 億、年增逾 5 倍，EPS 0.62 元",
            "date": "2026-03-03",
        },
        {
            "source": "鉅亨網",
            "title": "華邦電2月營收119.73億元，年增率高達88.45%",
            "date": "2026-03-10",
        },
        {
            "source": "經濟日報",
            "title": "華邦電：DRAM 缺貨到2027，記憶體面臨結構性變革",
            "date": "2026-02-10",
        },
        {
            "source": "TechNews 科技新報",
            "title": "小摩力挺華邦電目標價達到 140 元，兩大產品線獲利狀況如印鈔機",
            "date": "2026-01-23",
        },
        {
            "source": "自由財經",
            "title": "美100％關稅掃向記憶體，外媒點名華邦電、南亞科恐有致命麻煩",
            "date": "2026-03-28",
        },
        {
            "source": "經濟日報",
            "title": "美可能對記憶體課100%關稅，華邦電：直接銷美比重低",
            "date": "2026-03-29",
        },
    ]


def get_all_sample_data() -> dict:
    """Return all sample data in the same format as fetch_all()."""
    price_df = generate_price_data()
    info = generate_stock_info()

    return {
        "ticker": "2344",
        "info": info,
        "price": price_df.reset_index().to_dict(orient="records"),
        "latest_price": float(price_df["Close"].iloc[-1]),
        "latest_date": str(price_df.index[-1].date()),
        "monthly_revenue": generate_monthly_revenue(),
        "institutional": generate_institutional_data(),
        "shareholding": generate_shareholding_data(),
        "margin": [],
        "per_pbr": generate_per_pbr_data(),
    }
