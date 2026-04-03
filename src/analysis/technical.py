"""Technical analysis: indicators, support/resistance, and signals."""

import pandas as pd
import numpy as np
import ta


def compute_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Add technical indicators to price DataFrame."""
    close = df["Close"]
    high = df["High"]
    low = df["Low"]
    volume = df["Volume"]

    # Moving Averages
    df["MA5"] = close.rolling(5).mean()
    df["MA10"] = close.rolling(10).mean()
    df["MA20"] = close.rolling(20).mean()
    df["MA60"] = close.rolling(60).mean()

    # MACD
    macd = ta.trend.MACD(close)
    df["MACD"] = macd.macd()
    df["MACD_signal"] = macd.macd_signal()
    df["MACD_hist"] = macd.macd_diff()

    # RSI
    df["RSI"] = ta.momentum.RSIIndicator(close, window=14).rsi()

    # KD (Stochastic)
    stoch = ta.momentum.StochasticOscillator(high, low, close, window=9, smooth_window=3)
    df["K"] = stoch.stoch()
    df["D"] = stoch.stoch_signal()

    # Bollinger Bands
    bb = ta.volatility.BollingerBands(close)
    df["BB_upper"] = bb.bollinger_hband()
    df["BB_lower"] = bb.bollinger_lband()
    df["BB_mid"] = bb.bollinger_mavg()

    # Volume MA
    df["Vol_MA20"] = volume.rolling(20).mean()

    return df


def find_support_resistance(df: pd.DataFrame, window: int = 20) -> dict:
    """Find recent support and resistance levels."""
    recent = df.tail(window)
    return {
        "resistance": float(recent["High"].max()),
        "support": float(recent["Low"].min()),
        "resistance_date": str(recent["High"].idxmax().date()) if hasattr(recent["High"].idxmax(), "date") else str(recent["High"].idxmax()),
        "support_date": str(recent["Low"].idxmin().date()) if hasattr(recent["Low"].idxmin(), "date") else str(recent["Low"].idxmin()),
    }


def ma_analysis(df: pd.DataFrame) -> dict:
    """Analyze moving average structure."""
    latest = df.iloc[-1]
    close = latest["Close"]

    ma_values = {}
    for ma in ["MA5", "MA10", "MA20", "MA60"]:
        val = latest.get(ma)
        if pd.notna(val):
            ma_values[ma] = float(val)

    # Determine MA arrangement
    sorted_mas = sorted(ma_values.items(), key=lambda x: x[1], reverse=True)
    arrangement = [m[0] for m in sorted_mas]

    # Price vs MAs
    above = [k for k, v in ma_values.items() if close > v]
    below = [k for k, v in ma_values.items() if close <= v]

    # 20-day price change
    if len(df) >= 20:
        price_20d_ago = float(df.iloc[-20]["Close"])
        change_20d = (close - price_20d_ago) / price_20d_ago * 100
    else:
        change_20d = None

    return {
        "ma_values": ma_values,
        "arrangement": arrangement,
        "price_above": above,
        "price_below": below,
        "change_20d": round(change_20d, 2) if change_20d else None,
    }


def signal_summary(df: pd.DataFrame) -> dict:
    """Generate signal summary from latest indicators."""
    latest = df.iloc[-1]
    prev = df.iloc[-2] if len(df) > 1 else latest

    signals = {}

    # MACD
    if pd.notna(latest.get("MACD")) and pd.notna(latest.get("MACD_signal")):
        macd_val = float(latest["MACD"])
        macd_sig = float(latest["MACD_signal"])
        macd_hist = float(latest["MACD_hist"])
        prev_hist = float(prev["MACD_hist"]) if pd.notna(prev.get("MACD_hist")) else 0
        signals["MACD"] = {
            "value": round(macd_val, 4),
            "signal": round(macd_sig, 4),
            "histogram": round(macd_hist, 4),
            "crossover": "golden" if prev_hist < 0 and macd_hist >= 0 else ("death" if prev_hist > 0 and macd_hist <= 0 else "none"),
            "trend": "bullish" if macd_val > macd_sig else "bearish",
        }

    # RSI
    if pd.notna(latest.get("RSI")):
        rsi = float(latest["RSI"])
        signals["RSI"] = {
            "value": round(rsi, 2),
            "zone": "overbought" if rsi > 70 else ("oversold" if rsi < 30 else "neutral"),
        }

    # KD
    if pd.notna(latest.get("K")) and pd.notna(latest.get("D")):
        k = float(latest["K"])
        d = float(latest["D"])
        prev_k = float(prev["K"]) if pd.notna(prev.get("K")) else k
        prev_d = float(prev["D"]) if pd.notna(prev.get("D")) else d
        signals["KD"] = {
            "K": round(k, 2),
            "D": round(d, 2),
            "crossover": "golden" if prev_k < prev_d and k >= d else ("death" if prev_k > prev_d and k <= d else "none"),
            "zone": "overbought" if k > 80 else ("oversold" if k < 20 else "neutral"),
        }

    # Volume
    if pd.notna(latest.get("Volume")) and pd.notna(latest.get("Vol_MA20")):
        vol = float(latest["Volume"])
        vol_ma = float(latest["Vol_MA20"])
        signals["Volume"] = {
            "current": int(vol),
            "ma20": int(vol_ma),
            "ratio": round(vol / vol_ma, 2) if vol_ma > 0 else 0,
            "status": "above_avg" if vol > vol_ma * 1.2 else ("below_avg" if vol < vol_ma * 0.8 else "normal"),
        }

    return signals


def analyze(price_df: pd.DataFrame) -> dict:
    """Run full technical analysis."""
    df = compute_indicators(price_df.copy())
    latest = df.iloc[-1]

    return {
        "latest_close": float(latest["Close"]),
        "latest_date": str(df.index[-1].date()) if hasattr(df.index[-1], "date") else str(df.index[-1]),
        "indicators": signal_summary(df),
        "ma_analysis": ma_analysis(df),
        "support_resistance": find_support_resistance(df),
        "data_points": len(df),
    }


if __name__ == "__main__":
    import sys, json
    sys.path.insert(0, ".")
    from src.data.fetcher import fetch_price_data

    ticker = sys.argv[1] if len(sys.argv) > 1 else "2344"
    price_df = fetch_price_data(ticker)
    result = analyze(price_df)
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
