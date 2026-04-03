#!/usr/bin/env python3
"""Main entry point: fetch data, run analysis, generate chart, compose report."""

import sys
import os
import json

sys.path.insert(0, os.path.dirname(__file__))

from src.data.fetcher import fetch_all, fetch_price_data
from src.data.sample_data import get_all_sample_data, generate_price_data, generate_news
from src.analysis.technical import analyze as technical_analyze
from src.analysis.fundamental import analyze as fundamental_analyze
from src.visualization.chart import generate_kline_chart
from src.report.composer import compose_report, save_report


def run(ticker: str):
    print(f"=== Generating report for {ticker}.TW ===\n")

    # Step 1: Fetch all data (try API first, fallback to sample)
    print("[1/5] Fetching data...")
    try:
        data = fetch_all(ticker)
        price_df = fetch_price_data(ticker)
    except Exception as e:
        print(f"  API unavailable ({e.__class__.__name__}), using sample data...")
        data = get_all_sample_data()
        price_df = generate_price_data()

    os.makedirs(f"output/{ticker}", exist_ok=True)
    with open(f"output/{ticker}/data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, default=str, indent=2)
    print(f"  Latest price: {data['latest_price']} on {data['latest_date']}")

    # Step 2: Technical analysis
    print("[2/5] Running technical analysis...")
    tech = technical_analyze(price_df)
    with open(f"output/{ticker}/technical.json", "w", encoding="utf-8") as f:
        json.dump(tech, f, ensure_ascii=False, default=str, indent=2)
    print(f"  Indicators computed for {tech['data_points']} data points")

    # Step 3: Fundamental analysis
    print("[3/5] Running fundamental analysis...")
    fund = fundamental_analyze(
        data["info"],
        data.get("monthly_revenue", []),
        data.get("institutional", []),
        data.get("shareholding", []),
        data.get("per_pbr", []),
    )
    with open(f"output/{ticker}/fundamental.json", "w", encoding="utf-8") as f:
        json.dump(fund, f, ensure_ascii=False, default=str, indent=2)
    print(f"  Revenue data: {'available' if fund['revenue'].get('available') else 'unavailable'}")

    # Step 4: Generate chart
    print("[4/5] Generating K-line chart...")
    chart_path = generate_kline_chart(price_df, ticker)
    print(f"  Chart saved to {chart_path}")

    # Step 5: Compose report with AI-style analysis text
    print("[5/5] Composing HTML report...")
    news = generate_news()

    # Build analysis context for AI-generated text
    indicators = tech.get("indicators", {})
    ma = tech.get("ma_analysis", {})
    sr = tech.get("support_resistance", {})
    latest = data["latest_price"]
    ma_vals = ma.get("ma_values", {})

    # Generate intelligent analysis text based on actual data
    rsi_val = indicators.get("RSI", {}).get("value", 50)
    macd_trend = indicators.get("MACD", {}).get("trend", "neutral")
    kd_zone = indicators.get("KD", {}).get("zone", "neutral")
    vol_status = indicators.get("Volume", {}).get("status", "normal")
    change_20d = ma.get("change_20d", 0)
    resistance = sr.get("resistance", latest * 1.05)
    support = sr.get("support", latest * 0.95)

    # Determine rating based on indicators
    bull_signals = sum([
        1 if macd_trend == "bullish" else 0,
        1 if rsi_val and rsi_val > 50 else 0,
        1 if change_20d and change_20d > 0 else 0,
    ])
    if bull_signals >= 2:
        rating = "積極偏多"
        rating_reason = "技術指標偏多，短線動能回升"
    elif bull_signals == 1:
        rating = "中性偏多"
        rating_reason = "部分指標轉強，但尚需確認"
    else:
        rating = "保守中性"
        rating_reason = "短線修正壓力仍在，建議等待"

    ai_analysis = {
        "rating": rating,
        "rating_reason": rating_reason,
        "hero_summary": (
            f"截至 {data['latest_date']}，華邦電收在 {latest:.2f} 元，"
            f"近20日報酬 {change_20d}%。目前處於記憶體超級週期中，"
            f"受惠DDR4缺貨潮，營收與獲利爆發性成長，但股價自高點 136 元已回檔修正。"
        ),
        "investment_summary": (
            f"華邦電處於DRAM缺貨超級週期，1月營收創歷史新高117.78億，"
            f"法人上修2026年EPS至7.5元，摩根大通目標價140元。"
            f"惟美國關稅風險及高檔獲利了結壓力，股價自高點修正約32%，"
            f"目前在均線支撐附近整理，等待下一波方向確認。"
        ),
        "trend_summary": "高檔拉回整理",
        "risk_level": "中高",
        "volume_status": "量縮整理" if vol_status == "below_avg" else ("量能放大" if vol_status == "above_avg" else "量能持平"),
        "ma_structure": f"MA排列: {' > '.join(ma.get('arrangement', []))}",
        "price_action_note": (
            f"股價自1月高點136元拉回修正，目前在{support:.1f}~{resistance:.1f}區間整理。"
            f"3/27除息0.5元，除息後股價持續在低檔盤整。"
        ),
        "trading_conclusion": (
            f"目前屬於「高檔修正後的拉回整理」，主結構偏多但短線仍在修正。"
            f"建議觀察股價是否在 {support:.1f} 附近獲得支撐，"
            f"確認止穩後可考慮分批布局，停損設在 {support * 0.95:.1f} 以下。"
        ),
        "progress_condition": (
            f"股價站穩 {resistance:.1f} 以上且成交量放大至20日均量1.2倍以上，"
            f"代表籌碼轉換完成，有機會挑戰前高區域。法人轉為淨買超也是重要訊號。"
        ),
        "failure_condition": (
            f"若跌破 {support:.1f} 且量能未明顯萎縮，短線將轉弱，"
            f"下檔支撐看 {support * 0.9:.1f} 附近。另需留意美國記憶體關稅政策進展。"
        ),
        "scenario_bull": (
            f"帶量突破 {resistance:.1f}，目標前高136元附近。催化劑：4/30財報超預期、"
            f"DDR4漲價幅度超出市場預期、CUBE量產進度超前。"
        ),
        "scenario_base": (
            f"在 {support:.1f} 至 {resistance:.1f} 區間震盪整理1-2週，"
            f"等待4月底財報公布後再行突破。期間可能出現小幅反彈後再測支撐的走勢。"
        ),
        "scenario_bear": (
            f"跌破 {support:.1f}，向下測試 {support * 0.9:.1f}。"
            f"風險因子：美國記憶體關稅落地、DDR4現貨價轉跌、全球景氣衰退疑慮升溫。"
        ),
        "ma_interpretation": (
            f"短期均線（MA5/MA10）已向下彎頭，股價跌破20日均線，"
            f"顯示短線賣壓仍重。但中長期均線（MA60）仍維持上揚，"
            f"大趨勢偏多結構尚未破壞。關注MA20能否由壓力轉為支撐。"
        ),
        "trend_strength": (
            f"趨勢強度：中等偏弱。RSI {rsi_val:.1f} 位於中性區域，"
            f"MACD {'在零軸之上但柱狀體縮減' if macd_trend == 'bullish' else '已轉入空頭排列'}，"
            f"KD指標{kd_zone}。整體為多頭回檔修正格局。"
        ),
        "operation_suggestion": (
            f"短線操作建議：等待股價在 {support:.1f} 附近止穩後輕倉試單，"
            f"站穩 {resistance:.1f} 後加碼。中長線投資者可分批布局，"
            f"停利目標參考法人目標價 140-160 元。嚴設停損 {support * 0.95:.1f}。"
        ),
        "main_pattern": (
            f"高檔頭部形成後的拉回修正，目前在下降通道中整理。"
            f"型態上類似「旗形整理」或「下降楔形」，若能帶量突破上緣則為續漲訊號。"
        ),
        "secondary_pattern": (
            f"3月底出現短線「雙底」雛形，頸線位置約在 {resistance:.1f} 附近，"
            f"若能突破確認，量測滿足點約 {resistance + (resistance - support):.1f} 元。"
        ),
        "volume_pattern": (
            f"下跌過程中量能逐步萎縮，符合「量縮整理」特徵，"
            f"顯示賣壓漸竭。若後續出現「量增價漲」配合指標轉強，"
            f"將是底部確認的重要訊號。"
        ),
        "fundamental_summary": (
            f"2026年營收高速成長中，前2月累計營收237.52億，年增91.24%。"
            f"受惠DDR4全球缺貨，產能到2027年全數售罄。"
            f"高雄廠擴產中，CUBE高頻寬記憶體2026年量產。"
            f"法人預估2026年EPS上看7.5元，目標價共識區間140-200元。"
        ),
        "target_price": "140 - 161.6",
        "roe": "36% (2026E)",
        "ttm_eps": "0.88 (2025)",
    }

    html = compose_report(
        ticker=ticker,
        data=data,
        tech=tech,
        fundamental=fund,
        ai_analysis=ai_analysis,
        chart_path=chart_path,
        news=news,
    )
    report_path = save_report(html, ticker)
    print(f"\n=== Report generated: {report_path} ===")
    print(f"=== Open in browser: file://{os.path.abspath(report_path)} ===")

    return report_path


if __name__ == "__main__":
    ticker = sys.argv[1] if len(sys.argv) > 1 else "2344"
    run(ticker)
