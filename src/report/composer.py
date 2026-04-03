"""Report composer: assembles all analysis data into HTML report."""

import os
import json
from datetime import datetime
from pathlib import Path
from jinja2 import Environment, FileSystemLoader


TEMPLATE_DIR = Path(__file__).parent / "templates"


def format_number(n, unit=""):
    """Format large numbers (e.g., 億)."""
    if n is None:
        return "N/A"
    if isinstance(n, (int, float)):
        if abs(n) >= 1e8:
            return f"{n/1e8:,.0f} 億{unit}"
        elif abs(n) >= 1e4:
            return f"{n/1e4:,.0f} 萬{unit}"
        else:
            return f"{n:,.2f}{unit}"
    return str(n)


def safe_get(d, *keys, default="N/A"):
    """Safely navigate nested dict."""
    current = d
    for k in keys:
        if isinstance(current, dict):
            current = current.get(k, default)
        else:
            return default
    return current if current is not None else default


def compose_report(ticker: str, data: dict, tech: dict, fundamental: dict,
                   ai_analysis: dict = None, chart_path: str = None,
                   news: list = None) -> str:
    """Compose the HTML report from all analysis results.

    ai_analysis should contain Claude-generated text for:
      - rating, rating_reason, hero_summary, investment_summary
      - trend_summary, risk_level, volume_status
      - trading_conclusion, progress_condition, failure_condition
      - scenario_bull, scenario_base, scenario_bear
      - ma_interpretation, trend_strength, operation_suggestion
      - main_pattern, secondary_pattern, volume_pattern
      - fundamental_summary, target_price
    """
    ai = ai_analysis or {}
    info = data.get("info", {})
    indicators = tech.get("indicators", {})
    ma = tech.get("ma_analysis", {})
    sr = tech.get("support_resistance", {})
    ratios = fundamental.get("ratios", {})
    revenue = fundamental.get("revenue", {})
    inst = fundamental.get("institutional", {})
    shareholding = fundamental.get("shareholding", {})

    # Prepare revenue table data
    revenue_table = []
    for r in revenue.get("recent_months", []):
        revenue_table.append({
            "date": r.get("date", "")[:7],
            "revenue": format_number(r.get("revenue", 0)),
            "mom": f"{revenue.get('mom_change', 'N/A')}%" if r == revenue.get("recent_months", [{}])[-1] else "-",
            "yoy": f"{revenue.get('yoy_change', 'N/A')}%" if r == revenue.get("recent_months", [{}])[-1] else "-",
        })

    # Prepare institutional data
    inst_table = []
    for name, vals in inst.get("by_investor", {}).items():
        inst_table.append({
            "name": name,
            "buy": format_number(vals.get("total_buy", 0)),
            "sell": format_number(vals.get("total_sell", 0)),
            "net": vals.get("net", 0),
        })

    # Chart path - relative to output dir
    if chart_path and os.path.exists(chart_path):
        chart_rel = os.path.abspath(chart_path)
    else:
        chart_rel = None

    # Template variables
    context = {
        "ticker": ticker,
        "report_date": datetime.now().strftime("%Y/%m/%d"),
        "company_name": info.get("name", ticker),
        "sector": info.get("sector", "N/A"),
        "industry": info.get("industry", "N/A"),

        # Hero section
        "rating": ai.get("rating", "中性"),
        "rating_reason": ai.get("rating_reason", ""),
        "hero_summary": ai.get("hero_summary", ""),
        "investment_summary": ai.get("investment_summary", ""),
        "trend_summary": ai.get("trend_summary", ""),
        "risk_level": ai.get("risk_level", "中"),
        "volume_status": ai.get("volume_status", ""),

        # Metrics
        "latest_price": round(data.get("latest_price", 0), 2),
        "daily_change": round(float(indicators.get("Volume", {}).get("ratio", 0)) - 1, 2) if indicators.get("Volume") else "N/A",
        "change_20d": ma.get("change_20d", "N/A"),
        "market_cap_display": format_number(info.get("market_cap")),
        "pb_ratio": round(ratios.get("pb_ratio") or 0, 2),
        "pe_ratio": round(ratios.get("pe_ratio") or 0, 2) if ratios.get("pe_ratio") else "N/A",
        "week52_high": info.get("52w_high", "N/A"),
        "week52_low": info.get("52w_low", "N/A"),
        "dividend_yield": round(ratios.get("dividend_yield") or 0, 2),

        # Price action
        "chart_path": chart_rel,
        "ma_structure": ai.get("ma_structure", f"MA排列: {' > '.join(ma.get('arrangement', []))}"),
        "support": sr.get("support", "N/A"),
        "resistance": sr.get("resistance", "N/A"),
        "price_action_note": ai.get("price_action_note", ""),

        # Trading decision
        "trading_conclusion": ai.get("trading_conclusion", ""),
        "progress_condition": ai.get("progress_condition", ""),
        "failure_condition": ai.get("failure_condition", ""),

        # Scenarios
        "scenario_bull": ai.get("scenario_bull", ""),
        "scenario_base": ai.get("scenario_base", ""),
        "scenario_bear": ai.get("scenario_bear", ""),

        # Technical
        "ma_interpretation": ai.get("ma_interpretation", ""),
        "trend_strength": ai.get("trend_strength", ""),
        "macd_value": safe_get(indicators, "MACD", "value"),
        "macd_signal": safe_get(indicators, "MACD", "trend"),
        "rsi_value": safe_get(indicators, "RSI", "value"),
        "rsi_zone": safe_get(indicators, "RSI", "zone"),
        "k_value": safe_get(indicators, "KD", "K"),
        "d_value": safe_get(indicators, "KD", "D"),
        "kd_crossover": safe_get(indicators, "KD", "crossover"),
        "volume_ratio": safe_get(indicators, "Volume", "ratio"),
        "operation_suggestion": ai.get("operation_suggestion", ""),

        # Patterns
        "main_pattern": ai.get("main_pattern", ""),
        "secondary_pattern": ai.get("secondary_pattern", ""),
        "volume_pattern": ai.get("volume_pattern", ""),

        # Fundamentals
        "fundamental_summary": ai.get("fundamental_summary", ""),
        "target_price": ai.get("target_price", "N/A"),
        "revenue_data": revenue_table,
        "roe": ai.get("roe", "N/A"),
        "ttm_eps": ai.get("ttm_eps", "N/A"),

        # Chips
        "institutional_data": inst_table,
        "large_holder_pct": shareholding.get("large_holder_pct", ""),
        "company_description": info.get("description", ""),

        # News
        "news_items": news or [],
    }

    env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))
    template = env.get_template("report.html.j2")
    return template.render(**context)


def save_report(html: str, ticker: str, output_dir: str = "output") -> str:
    """Save HTML report to file."""
    os.makedirs(f"{output_dir}/{ticker}", exist_ok=True)
    path = f"{output_dir}/{ticker}/report.html"
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return path
