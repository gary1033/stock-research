---
name: generate-chart
description: "Generate a candlestick K-line chart with MA5/10/20/60 moving averages and volume for a Taiwan stock using mplfinance."
---

# Chart Generation

Generate publication-quality candlestick chart with technical overlays.

## Usage
```bash
python src/visualization/chart.py {ticker}
```

## Chart Features
- Daily candlestick (K-line) chart
- Moving averages: MA5 (blue), MA10 (orange), MA20 (green), MA60 (red)
- Volume bars with up/down coloring (Taiwan style: red=up, green=down)
- Clean styling with grid lines and proper date axis

## Output
- `output/{ticker}/kline.png` — PNG image at 150 DPI, 12x7 inches
- Embedded in the HTML report via absolute file path
