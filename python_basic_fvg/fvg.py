#!/usr/bin/env python
# coding: utf-8

# In[1]:


import pandas as pd

# ==============================
# 1. Load data from CSV
# ==============================

# Adjust this to your actual filename and header structure
# Example for a "clean" CSV with a single header row:
# df = pd.read_csv("Aberdeen_ABDN_daily.csv", parse_dates=["Date"], index_col="Date")

# Example adapted to your multi-header format (3 header lines):
cols = ["Date","Close","High","Low","Open","Volume","EMA_8","SMA_20","SMA_200"]
#Aberdeen_ABDN_monthlywithEMAandSMA
df = pd.read_csv(
    "Aberdeen_ABDN_monthlywithEMAandSMA.csv",
    skiprows=2,         # skip 'Price,...' and 'Ticker,...'
    names=cols,
    header=0
)


# In[2]:


df["Date"] = pd.to_datetime(df["Date"])
df = df.set_index("Date")

# Ensure numeric columns
for c in ["Open", "High", "Low", "Close", "Volume"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")

# Sort by date just in case
df = df.sort_index()

# ==============================
# 2. Detect bullish fair value gaps (3-candle pattern)
# ==============================

# Initialize columns to mark FVGs
df["Bullish_FVG"] = False
df["FVG_Low"] = pd.NA
df["FVG_High"] = pd.NA

# We need at least 3 candles; skip first and last
for i in range(1, len(df) - 1):
    # Use .iloc for positional indexing
    high_prev = df["High"].iloc[i - 1]  # candle 1 high
    low_curr  = df["Low"].iloc[i]       # candle 2 low
    low_next  = df["Low"].iloc[i + 1]   # candle 3 low

    # Bullish FVG condition (ICT-style 3-candle imbalance)
    # Previous high is below both current and next low
    if low_curr > high_prev and low_next > high_prev:
        # Determine gap bounds
        fvg_low = high_prev
        fvg_high = min(low_curr, low_next)

        # Mark the *middle* candle as the FVG origin / identifier
        df.at[df.index[i], "Bullish_FVG"] = True
        df.at[df.index[i], "FVG_Low"] = fvg_low
        df.at[df.index[i], "FVG_High"] = fvg_high

# ==============================
# 3. Inspect and save the result
# ==============================

# Show only rows where a bullish FVG is detected
fvg_rows = df[df["Bullish_FVG"]]
print("Bullish FVGs found:\n")
print(fvg_rows[["Open","High","Low","Close","FVG_Low","FVG_High"]])

# Save to a new CSV with FVG annotations

df.to_csv("Aberdeen_with_bullish_FVGs.csv")
print("\nSaved annotated data with FVGs to 'Aberdeen_with_bullish_FVGs.csv'")


# In[ ]:




