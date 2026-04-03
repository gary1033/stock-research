---
name: technical-analysis
description: "Run technical analysis on a Taiwan stock including MA crossovers, MACD, RSI, KD, Bollinger Bands, support/resistance levels, and trend assessment."
---

# Technical Analysis

Compute technical indicators and generate trading signals for a stock.

## Usage
```bash
python src/analysis/technical.py {ticker}
```

## Indicators Computed
- **Moving Averages**: MA5, MA10, MA20, MA60
- **MACD**: MACD line, signal line, histogram, crossover detection
- **RSI**: 14-period RSI with overbought/oversold zones
- **KD (Stochastic)**: K/D values with crossover detection
- **Bollinger Bands**: upper/lower/middle bands
- **Volume**: current vs 20-day average ratio
- **Support/Resistance**: recent 20-day high/low levels

## Output
- JSON with latest indicator values, MA arrangement, signals, and support/resistance
- Used by report-composer to fill Technical Dashboard and Trading Decision sections
