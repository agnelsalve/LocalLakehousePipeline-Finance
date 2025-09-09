import os
import duckdb
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Finance Lakehouse Analytics", layout="wide")
st.title("📊 Local Lakehouse — Finance Analytics")

DB_PATH = "data/warehouse/finance.duckdb"

if not os.path.exists(DB_PATH):
    st.error("Run the pipeline first: `python src/pipeline.py`")
    st.stop()

con = duckdb.connect(DB_PATH, read_only=True)

st.sidebar.header("Controls")
start = st.sidebar.date_input("Start", None)
end = st.sidebar.date_input("End", None)
tickers = con.execute("SELECT DISTINCT ticker FROM silver.prices ORDER BY 1").df()["ticker"].tolist()
sel_tickers = st.sidebar.multiselect("Tickers", tickers, default=tickers[:3])

q_base = "SELECT * FROM silver.prices"
df = con.execute(q_base).df()
if sel_tickers:
    df = df[df["ticker"].isin(sel_tickers)]
if start:
    df = df[df["date"] >= pd.to_datetime(start)]
if end:
    df = df[df["date"] <= pd.to_datetime(end)]

tab1, tab2, tab3 = st.tabs(["Prices", "Returns", "Portfolio"])

with tab1:
    st.subheader("Close Price")
    last = df.sort_values("date")
    fig = px.line(last, x="date", y="close", color="ticker")
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.subheader("Log Returns & Rolling Vol (21d)")
    fig1 = px.line(df.sort_values("date"), x="date", y="log_return", color="ticker")
    st.plotly_chart(fig1, use_container_width=True)
    fig2 = px.line(df.sort_values("date"), x="date", y="roll_vol_21", color="ticker")
    st.plotly_chart(fig2, use_container_width=True)

with tab3:
    st.subheader("Equal-Weight Portfolio")
    port = con.execute("SELECT * FROM gold.portfolio ORDER BY date").df()
    if start:
        port = port[port["date"] >= pd.to_datetime(start)]
    if end:
        port = port[port["date"] <= pd.to_datetime(end)]
    figp = px.line(port, x="date", y="ew_log_return", title="Daily EW Log Return")
    st.plotly_chart(figp, use_container_width=True)
    st.metric("Mean Daily Return", f"{port['ew_log_return'].mean():.5f}")
    st.metric("Daily Volatility", f"{port['ew_log_return'].std():.5f}")
