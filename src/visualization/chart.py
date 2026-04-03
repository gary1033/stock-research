"""Generate candlestick chart with moving averages."""

import os
import pandas as pd
import mplfinance as mpf


def generate_kline_chart(price_df: pd.DataFrame, ticker: str, output_dir: str = "output") -> str:
    """Generate a K-line chart with MA5/10/20/60 and volume."""
    os.makedirs(f"{output_dir}/{ticker}", exist_ok=True)
    output_path = f"{output_dir}/{ticker}/kline.png"

    df = price_df.copy()
    if not isinstance(df.index, pd.DatetimeIndex):
        df.index = pd.to_datetime(df.index)

    # Calculate MAs
    ma5 = mpf.make_addplot(df["Close"].rolling(5).mean(), color="#1f77b4", width=1)
    ma10 = mpf.make_addplot(df["Close"].rolling(10).mean(), color="#ff7f0e", width=1)
    ma20 = mpf.make_addplot(df["Close"].rolling(20).mean(), color="#2ca02c", width=1.2)
    ma60_data = df["Close"].rolling(60).mean()

    adds = [ma5, ma10, ma20]
    if ma60_data.notna().sum() > 0:
        ma60 = mpf.make_addplot(ma60_data, color="#d62728", width=1.2)
        adds.append(ma60)

    # Style
    mc = mpf.make_marketcolors(up="r", down="g", edge="inherit", wick="inherit", volume="in")
    style = mpf.make_mpf_style(marketcolors=mc, gridstyle=":", y_on_right=True)

    start_date = df.index[0].strftime("%Y-%m-%d")
    end_date = df.index[-1].strftime("%Y-%m-%d")
    title = f"{ticker}.TW | {start_date} to {end_date}"

    mpf.plot(
        df,
        type="candle",
        style=style,
        title=title,
        volume=True,
        addplot=adds,
        figsize=(12, 7),
        savefig=dict(fname=output_path, dpi=150, bbox_inches="tight"),
    )

    return output_path


if __name__ == "__main__":
    import sys
    sys.path.insert(0, ".")
    from src.data.fetcher import fetch_price_data

    ticker = sys.argv[1] if len(sys.argv) > 1 else "2344"
    df = fetch_price_data(ticker)
    path = generate_kline_chart(df, ticker)
    print(f"Chart saved to {path}")
