import os, argparse
import duckdb
import pandas as pd

CLEAN_DIR = "data/clean"
WH_DIR = "data/warehouse"
DB_PATH = os.path.join(WH_DIR, "finance.duckdb")

def ensure_dirs():
    os.makedirs(WH_DIR, exist_ok=True)

def load_to_duckdb():
    ensure_dirs()
    con = duckdb.connect(DB_PATH)
    # create schemas
    con.execute("CREATE SCHEMA IF NOT EXISTS silver;")
    con.execute("CREATE SCHEMA IF NOT EXISTS gold;")

    prices_path = os.path.join(CLEAN_DIR, "prices_silver.parquet")
    con.execute(f"CREATE OR REPLACE TABLE silver.prices AS SELECT * FROM read_parquet('{prices_path}');")

    macro_path = os.path.join(CLEAN_DIR, "macro_silver.parquet")
    if os.path.exists(macro_path):
        con.execute(f"CREATE OR REPLACE TABLE silver.macro AS SELECT * FROM read_parquet('{macro_path}');")

    # gold: daily factors (join macro, aggregate per day)
    con.execute("""        CREATE OR REPLACE TABLE gold.daily_factors AS
        WITH base AS (
            SELECT date::DATE as date, ticker, close, log_return, roll_vol_21
            FROM silver.prices
        )
        SELECT *
        FROM base
    """)

    # gold: simple equal-weight portfolio
    con.execute("""        CREATE OR REPLACE TABLE gold.portfolio AS
        SELECT
            date::DATE as date,
            AVG(log_return) AS ew_log_return,
            STDDEV(log_return) AS cross_sec_vol
        FROM silver.prices
        GROUP BY 1
        ORDER BY 1;
    """)

    con.close()
    print("Loaded to DuckDB:", DB_PATH)

if __name__ == "__main__":
    load_to_duckdb()
