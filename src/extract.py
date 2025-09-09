import os, json, argparse
import pandas as pd
import yfinance as yf
from pandas_datareader import data as pdr
from datetime import datetime
import yaml

RAW_DIR = "data/raw"

def ensure_dirs():
    os.makedirs(RAW_DIR, exist_ok=True)

def load_config(cfg_path="src/config.yaml"):
    with open(cfg_path, "r") as f:
        return yaml.safe_load(f)

def extract_prices(tickers, start, end):
    df = yf.download(tickers, start=start, end=end, group_by='ticker', auto_adjust=True, threads=True)
    # Flatten multi-index to tidy format
    frames = []
    for t in tickers:
        sub = df[t].copy()
        sub.columns = [c.lower() for c in sub.columns]
        sub["ticker"] = t
        frames.append(sub.reset_index().rename(columns={"index":"date"}))
    tidy = pd.concat(frames, ignore_index=True)
    return tidy

def extract_fred(series_ids, start):
    frames = []
    for sid in series_ids:
        s = pdr.DataReader(sid, 'fred', start)
        s = s.rename(s.name if hasattr(s, 'name') else {sid: "value"})
        s = s.to_frame(name="value") if isinstance(s, pd.Series) else s
        s["series_id"] = sid
        s = s.reset_index().rename(columns={"DATE": "date", "date": "date"})
        frames.append(s)
    return pd.concat(frames, ignore_index=True)

def main():
    ensure_dirs()
    cfg = load_config()
    start = cfg.get("start", "2018-01-01")
    end = cfg.get("end", None)
    tickers = cfg["tickers"]
    fred_series = cfg.get("fred_series", [])

    prices = extract_prices(tickers, start, end)
    prices.to_parquet(os.path.join(RAW_DIR, "prices.parquet"), index=False)

    if fred_series:
        macro = extract_fred(fred_series, start)
        macro.to_parquet(os.path.join(RAW_DIR, "macro.parquet"), index=False)

    print("Extracted:", {"prices": len(prices), "macro": len(macro) if fred_series else 0})

if __name__ == "__main__":
    main()
