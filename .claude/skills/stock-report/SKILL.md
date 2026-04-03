---
name: stock-report
description: "Generate a comprehensive equity research report for a Taiwan stock. TRIGGER when user asks to analyze a stock, generate a stock report, research a Taiwan stock, or mentions a ticker like 2344, 1303, 2330. Also trigger for '分析', '研究報告', '股票分析'."
---

# Stock Report Generator

You are generating a comprehensive equity research report for a Taiwan stock.

## Input
The user provides a Taiwan stock ticker number (e.g., 2344, 1303, 2330).

## Process

1. **Fetch Data**: Run `python src/data/fetcher.py {ticker}` to get all market data
2. **Technical Analysis**: Run `python src/analysis/technical.py {ticker}` to compute indicators
3. **Generate Chart**: Run `python src/visualization/chart.py {ticker}` to create K-line chart
4. **Compose Report**: Run `python run_report.py {ticker}` to generate the full HTML report

If the API is unavailable (proxy/network issues), the system will fallback to sample data.

## Output
- HTML report at `output/{ticker}/report.html`
- K-line chart at `output/{ticker}/kline.png`
- Data files at `output/{ticker}/`

## AI Analysis
After gathering numerical data, use the technical indicators and fundamental data to write:
- Investment rating and reasoning (投資評等)
- Trading decision with entry/progress/failure conditions (交易決策)
- Scenario analysis: bullish/base/bearish (情境推演)
- Pattern recognition descriptions (型態分析)
- Trend strength assessment (趨勢強度)

Write all analysis text in Traditional Chinese (繁體中文).
