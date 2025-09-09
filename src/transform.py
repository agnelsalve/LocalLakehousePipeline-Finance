import os, argparse
import pandas as pd
import numpy as np

RAW_DIR = "data/raw"
CLEAN_DIR = "data/clean"

def ensure_dirs():
    os.makedirs(CLEAN_DIR, exist_ok=True)

def transform_prices():
    df = pd.read_parquet(os.path.join(RAW_DIR, "prices.parquet"))
    # Rename 'Date' to 'date' if needed
    if 'Date' in df.columns:
        df = df.rename(columns={'Date': 'date'})
    # basic validation
    df = df.dropna(subset=["close"])
    df = df[df["close"] > 0]
    # features
    df = df.sort_values(["ticker", "date"])
    df["log_return"] = df.groupby("ticker")["close"].transform(lambda s: np.log(s).diff())
    df["roll_vol_21"] = df.groupby("ticker")["log_return"].transform(lambda s: s.rolling(21).std())
    df.to_parquet(os.path.join(CLEAN_DIR, "prices_silver.parquet"), index=False)
    return df

def transform_macro():
    pth = os.path.join(RAW_DIR, "macro.parquet")
    if not os.path.exists(pth):
        return None
    df = pd.read_parquet(pth)
    # Find the macro value column (not 'date' or 'series_id')
    value_col = [c for c in df.columns if c not in ["date", "series_id"]][0]
    df = df.rename(columns={value_col: "value"})
    df = df.dropna(subset=["value"])
    df = df.rename(columns={"value": "macro_value"})
    return df.to_parquet(os.path.join(CLEAN_DIR, "macro_silver.parquet"), index=False)

def main():
    ensure_dirs()
    transform_prices()
    transform_macro()
    print("Transformed silver datasets.")

if __name__ == "__main__":
    main()
