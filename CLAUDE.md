# Stock Research Agent System

台股個股研究報告自動生成系統，產出類似 ACE Equity Research Note 的完整報告。

## 架構

- **5 個 Agent**: data-fetcher, technical-analyzer, fundamental-analyzer, news-catalyst, report-composer
- **7 個 Skill**: `/stock-report` (主入口) + 6 個子 skill
- **技術棧**: Python + FinMind API + mplfinance + Jinja2

## 使用方式

```bash
# 直接執行
python run_report.py 2344

# 透過 Claude Code skill
/stock-report 2344
```

## 數據源

- FinMind API (需在 .env 設定 FINMIND_TOKEN)
- 當 API 不可用時會使用 sample data

## 輸出

報告輸出至 `output/{ticker}/` 目錄:
- `report.html` - 完整 HTML 研究報告
- `kline.png` - K 線圖
- `data.json` / `technical.json` / `fundamental.json` - 原始數據
