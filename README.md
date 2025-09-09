# Local Lakehouse Pipeline (Finance) — Bronze → Silver → Gold

End-to-end **local** data engineering project that feels like a cloud pipeline but runs on your laptop.
- **Extract**: Open financial datasets (prices via `yfinance`, macro factors via FRED).
- **Transform**: Clean/validate, compute returns & features.
- **Load**: Write to **DuckDB** warehouse (parquet + SQL).
- **Orchestrate**: **Prefect** flow to run the pipeline.
- **Serve**: **Streamlit** analytics dashboard (portfolio, rolling risk, factor view).

> Everything runs locally; internet is only needed when *you* run extraction to pull open data.

---

## 📁 Repo

```
LocalLakehousePipeline-Finance/
├── data/
│   ├── raw/            # bronze (CSV/Parquet)
│   ├── clean/          # silver
│   └── warehouse/      # gold (DuckDB .db and parquet)
├── src/
│   ├── config.yaml
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   └── pipeline.py     # Prefect orchestration
├── warehouse/
│   └── queries.sql
├── dashboard/
│   └── analytics_app.py
├── requirements.txt
└── README.md
```

---

## 🚀 Quickstart

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 1) Configure tickers & dates
Edit `src/config.yaml` (defaults provided for SPY, AAPL, MSFT, GOOGL).

### 2) Run the pipeline (Prefect)
```bash
python src/pipeline.py
```
This will:
- Download OHLCV price data (yfinance) + FRED macro (FEDFUNDS) → **bronze**
- Clean & compute features (log returns, rolling vol) → **silver**
- Load into **DuckDB** as `prices_silver`, `macro_silver` and materialize **gold** tables:
  - `daily_factors_gold`, `portfolio_gold`

### 3) Explore with SQL
```bash
duckdb data/warehouse/finance.duckdb -c "SELECT * FROM portfolio_gold LIMIT 10;"
```

### 4) Launch analytics dashboard
```bash
streamlit run dashboard/analytics_app.py
```
<img width="1918" height="1020" alt="image" src="https://github.com/user-attachments/assets/07d96497-6ff1-43fa-9c5c-1e9c13aec28a" />



---

## 🧠 What Recruiters See

- Lakehouse layers (**Bronze/Silver/Gold**), **orchestration (Prefect)**, **warehouse (DuckDB)**, and **BI (Streamlit/Plotly)**.
- Real open-data extraction + reproducible pipeline + SQL queries.

---

## 🔒 Notes

- Uses open sources (Yahoo Finance via yfinance, FRED via pandas-datareader) for **personal/educational** use.
- No secrets required. Internet needed only when you run extraction.

---

## 🧩 Next Ideas

- Swap DuckDB for **SQLite** or add **dbt** for SQL modeling.
- Add **Great Expectations** for data quality tests.
- Containerize with **Docker**.
