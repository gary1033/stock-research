---
name: fetch-stock-data
description: "Fetch historical price, volume, revenue, and institutional data for a Taiwan stock from FinMind API or sample data."
---

# Fetch Stock Data

Retrieve all raw data for a given Taiwan stock ticker.

## Usage
```bash
python src/data/fetcher.py {ticker}
```

## Data Sources
- **FinMind API** (requires FINMIND_TOKEN in .env)
  - TaiwanStockPrice — daily OHLCV
  - TaiwanStockMonthRevenue — monthly revenue
  - TaiwanStockInstitutionalInvestorsBuySell — institutional buy/sell
  - TaiwanStockHoldingSharesPer — shareholding distribution
  - TaiwanStockPER — PE ratio and PBR
- **Sample data fallback** when API unavailable

## Output
- `output/{ticker}/data.json` — All fetched data in JSON format
