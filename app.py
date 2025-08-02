# filename: app.py

import streamlit as st
import yfinance as yf
import pandas as pd

st.set_page_config(page_title="📈 Stock Signal Screener", layout="wide")

st.title("📊 NSE Stock Signal Screener")
st.markdown("Get BUY/SELL/HOLD signals based on daily price change and volume filter.")

# Sidebar Inputs
symbols_input = st.sidebar.text_area(
    "Enter NSE stock symbols (comma separated)", 
    "RELIANCE.NS, TCS.NS, INFY.NS, HDFCBANK.NS"
)

volume_threshold = st.sidebar.number_input("Minimum Volume", value=100000, step=10000)

# Parse symbols
symbols = [sym.strip().upper() for sym in symbols_input.split(",") if sym.strip()]

@st.cache_data
def get_stock_data(symbol, volume_threshold):
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period="5d")
        if hist.empty:
            return None

        latest = hist.iloc[-1]
        prev = hist.iloc[-2]

        close_price = latest["Close"]
        volume = latest["Volume"]

        signal = "HOLD"
        if close_price > prev["Close"] * 1.03:
            signal = "BUY"
        elif close_price < prev["Close"] * 0.97:
            signal = "SELL"

        if volume < volume_threshold:
            return None

        return {
            "Symbol": symbol,
            "Close Price (₹)": round(close_price, 2),
            "Prev Close (₹)": round(prev["Close"], 2),
            "Volume": int(volume),
            "Signal": signal,
            "Target (7% ↑)": round(close_price * 1.07, 2),
            "Stop Loss (5% ↓)": round(close_price * 0.95, 2)
        }

    except Exception as e:
        return None

# Fetch Data
results = []
with st.spinner("🔍 Fetching data..."):
    for symbol in symbols:
        data = get_stock_data(symbol, volume_threshold)
        if data:
            results.append(data)

# Show Table
if results:
    df = pd.DataFrame(results)
    st.success(f"✅ Showing signals for {len(df)} stock(s)")
    st.dataframe(df.style.applymap(
        lambda x: 'color: green' if x == 'BUY' else 'color: red' if x == 'SELL' else '', subset=['Signal']
    ), use_container_width=True)
else:
    st.warning("No stocks matched the criteria or data not available.")
