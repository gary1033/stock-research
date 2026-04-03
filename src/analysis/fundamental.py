"""Fundamental analysis: revenue trends, ratios, sector comparison."""

import pandas as pd
import numpy as np


def analyze_revenue(revenue_data: list) -> dict:
    """Analyze monthly revenue trends."""
    if not revenue_data:
        return {"available": False}

    df = pd.DataFrame(revenue_data)
    if "revenue" not in df.columns:
        return {"available": False}

    df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce")
    df = df.dropna(subset=["revenue"]).sort_values("date")

    if df.empty:
        return {"available": False}

    latest = df.iloc[-1]
    records = []
    for _, row in df.tail(6).iterrows():
        records.append({
            "date": str(row.get("date", "")),
            "revenue": float(row["revenue"]),
            "revenue_year": int(row.get("revenue_year", 0)),
            "revenue_month": int(row.get("revenue_month", 0)),
        })

    # YoY and MoM
    latest_rev = float(latest["revenue"])
    yoy = mom = None
    if len(df) >= 13:
        yoy_rev = float(df.iloc[-13]["revenue"])
        if yoy_rev > 0:
            yoy = round((latest_rev - yoy_rev) / yoy_rev * 100, 2)
    if len(df) >= 2:
        prev_rev = float(df.iloc[-2]["revenue"])
        if prev_rev > 0:
            mom = round((latest_rev - prev_rev) / prev_rev * 100, 2)

    # Cumulative
    if "revenue_year" in df.columns:
        current_year = df.iloc[-1].get("revenue_year")
        ytd = df[df["revenue_year"] == current_year]["revenue"].sum()
    else:
        ytd = None

    return {
        "available": True,
        "latest_revenue": latest_rev,
        "latest_date": str(latest.get("date", "")),
        "yoy_change": yoy,
        "mom_change": mom,
        "ytd_revenue": float(ytd) if ytd else None,
        "recent_months": records,
    }


def analyze_ratios(info: dict, per_pbr_data: list) -> dict:
    """Analyze financial ratios."""
    result = {
        "pe_ratio": info.get("pe_ratio"),
        "forward_pe": info.get("forward_pe"),
        "pb_ratio": info.get("pb_ratio"),
        "dividend_yield": round(info.get("dividend_yield", 0) * 100, 2) if info.get("dividend_yield") else None,
        "market_cap_twd": info.get("market_cap"),
    }

    # Latest PER/PBR from FinMind
    if per_pbr_data:
        df = pd.DataFrame(per_pbr_data).sort_values("date")
        if not df.empty:
            latest = df.iloc[-1]
            result["finmind_pe"] = latest.get("PER")
            result["finmind_pbr"] = latest.get("PBR")

    return result


def analyze_institutional(institutional_data: list) -> dict:
    """Analyze institutional investor activity."""
    if not institutional_data:
        return {"available": False}

    df = pd.DataFrame(institutional_data)
    if df.empty:
        return {"available": False}

    # Convert buy/sell columns to numeric
    for col in ["buy", "sell"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    result = {"available": True, "by_investor": {}}

    if "name" in df.columns:
        for investor_name, group in df.groupby("name"):
            net = group["buy"].sum() - group["sell"].sum()
            result["by_investor"][investor_name] = {
                "total_buy": int(group["buy"].sum()),
                "total_sell": int(group["sell"].sum()),
                "net": int(net),
            }

    return result


def analyze_shareholding(shareholding_data: list) -> dict:
    """Analyze shareholding distribution."""
    if not shareholding_data:
        return {"available": False}

    df = pd.DataFrame(shareholding_data)
    if df.empty:
        return {"available": False}

    # Get latest date
    df = df.sort_values("date")
    latest_date = df["date"].iloc[-1]
    latest = df[df["date"] == latest_date]

    result = {
        "available": True,
        "date": str(latest_date),
        "distribution": [],
    }

    for _, row in latest.iterrows():
        result["distribution"].append({
            "level": row.get("HoldingSharesLevel", ""),
            "people": row.get("people", 0),
            "percent": row.get("percent", 0),
        })

    # Calculate large holder (400+ shares = 大戶) percentage
    if "HoldingSharesLevel" in latest.columns and "percent" in latest.columns:
        latest["percent"] = pd.to_numeric(latest["percent"], errors="coerce")
        large = latest[latest["HoldingSharesLevel"].astype(str).str.contains("400|500|600|700|800|900|1,000|above", na=False)]
        result["large_holder_pct"] = round(large["percent"].sum(), 2)

    return result


def analyze(info: dict, revenue_data: list, institutional_data: list,
            shareholding_data: list, per_pbr_data: list) -> dict:
    """Run full fundamental analysis."""
    return {
        "company": {
            "name": info.get("name", ""),
            "sector": info.get("sector", ""),
            "industry": info.get("industry", ""),
            "description": info.get("description", ""),
        },
        "revenue": analyze_revenue(revenue_data),
        "ratios": analyze_ratios(info, per_pbr_data),
        "institutional": analyze_institutional(institutional_data),
        "shareholding": analyze_shareholding(shareholding_data),
    }
