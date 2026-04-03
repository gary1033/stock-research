---
name: stock-report
description: "Generate a comprehensive equity research report (ACE Research Note style) for a Taiwan stock. TRIGGER when user asks to analyze a stock, generate a stock report, research a Taiwan stock, or mentions a ticker like 2344, 2330, 1303.TW. Usage: /stock-report <ticker>"
user-invocable: true
---

# Stock Report Generator

Generate a full equity research report for a Taiwan-listed stock.

## Input
- `ticker`: Taiwan stock ticker number (e.g., 2344, 2330, 1303)

## Steps

1. **Fetch Data** — Run `python src/data/fetcher.py {ticker}` to get price, revenue, institutional, and chip data. If API fails, sample data will be used automatically.

2. **Technical Analysis** — Run `python src/analysis/technical.py {ticker}` to compute MA, MACD, RSI, KD, support/resistance levels.

3. **Generate Chart** — Run `python src/visualization/chart.py {ticker}` to create K-line chart with moving averages.

4. **Run Full Report** — Run `python run_report.py {ticker}` to execute the full pipeline and generate HTML report.

5. **AI Enhancement** — After the base report is generated, read `output/{ticker}/technical.json` and `output/{ticker}/fundamental.json`, then use Claude's analysis to generate:
   - 投資評等 (Investment Rating)
   - 交易決策 (Trading Decision: entry/progress/failure conditions)
   - 情境推演 (Scenario Map: bull/base/bear)
   - 型態分析 (Pattern Recognition)
   - 趨勢判斷 narrative text

6. **Output** — Report is saved to `output/{ticker}/report.html`. Open it in a browser to view.

## Output Files
- `output/{ticker}/report.html` — Full HTML research report
- `output/{ticker}/kline.png` — K-line chart
- `output/{ticker}/data.json` — Raw data
- `output/{ticker}/technical.json` — Technical indicators
- `output/{ticker}/fundamental.json` — Fundamental analysis
