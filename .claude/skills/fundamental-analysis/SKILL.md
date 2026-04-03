---
name: fundamental-analysis
description: "Analyze fundamental data for a Taiwan stock including monthly revenue trends, financial ratios (PE, PBR, ROE), institutional investor activity, and shareholding distribution."
---

# Fundamental Analysis

Analyze fundamental and chip (籌碼) data for a stock.

## Usage
```python
from src.analysis.fundamental import analyze
result = analyze(info, revenue_data, institutional_data, shareholding_data, per_pbr_data)
```

## Analysis Includes
- **Revenue Trends**: latest monthly revenue, YoY/MoM changes, YTD cumulative
- **Financial Ratios**: PE ratio, PBR, dividend yield, forward PE
- **Institutional Activity**: foreign investors, investment trust, dealer buy/sell totals
- **Shareholding**: distribution by level, large holder (400+ shares) percentage

## Output
- `output/{ticker}/fundamental.json`
