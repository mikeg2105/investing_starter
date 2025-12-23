#!/usr/bin/env python
# coding: utf-8
#How to use
#- Install dependencies (if not already):
#pip install yfinance pandas
#- Save the script as, for example, fvg_detector.py.
#- Adjust at the top of the script:
#- TICKERS
#- START_DATE
#- END_DATE
#- INTERVAL
#- OUTPUT_CSV
#- Run:
#python fvg_detector.py
#- 
#python fvg_detector.py

#- Open fvg_results.csv ##in Excel or your analysis environment.
#It will contain rows like:
#- Ticker
#- Date
#- Type (Bullish or Bearish)
#- FVG_Low
#- FVG_High

#What’s New in This Version
#✅ Start_Time
#Timestamp of the candle before the imbalance (candle i‑1).
#✅ End_Time
#Timestamp of the candle after the imbalance (candle i+1).
#✅ Example Output Row
#|  |  |  |  |  |  |  | 
#|  |  |  |  |  |  |  | 


#This makes it easy to:
#- Plot the exact FVG window
#- Backtest FVG fills
#- Align with intraday TradingView charts



# In[41]:


import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import datetime
import datetime as dt




# In[ ]:





# In[4]:


# ==============================
# USER SETTINGS
# ==============================

TICKERS = ["^BARC.L","RIO.L","TSCO.L", "^NDX", "^FTSE"]   # Any Yahoo Finance tickers
#START_DATE = "2020-01-01"
#END_DATE   = "2025-01-01"

START_DATE = dt.datetime(2025, 12, 01, 9, 0) # 9:00 AM 
END_DATE = dt.datetime(2025, 12, 22, 16, 30) # 4:30 PM

INTERVAL   = "15m"   # intraday intervals allowed: 1m, 5m, 15m, 1h, etc.

OUTPUT_CSV = "fvg_results_with_times.csv"


# In[5]:


# ==============================
# FVG DETECTION FUNCTION
# ==============================

def detect_fvgs(df: pd.DataFrame, ticker: str) -> pd.DataFrame:
    df = df.sort_index().copy()

    fvg_records = []

    for i in range(1, len(df) - 1):
        idx_prev = df.index[i - 1]   # candle 1
        idx_curr = df.index[i]       # candle 2 (origin)
        idx_next = df.index[i + 1]   # candle 3

        high_prev = df["High"].iloc[i - 1].item()
        low_curr  = df["Low"].iloc[i].item()
        low_next  = df["Low"].iloc[i + 1].item()

        low_prev  = df["Low"].iloc[i - 1].item()
        high_curr = df["High"].iloc[i].item()
        high_next = df["High"].iloc[i + 1].item()

        # -----------------------
        # ✅ Bullish FVG
        # -----------------------
        if (low_curr > high_prev) and (low_next > high_prev):
            fvg_records.append({
                "Ticker": ticker,
                "Date": idx_curr,
                "Type": "Bullish",
                "FVG_Low": high_prev,
                "FVG_High": min(low_curr, low_next),
                "Start_Time": idx_prev,
                "End_Time": idx_next
            })

        # -----------------------
        # ✅ Bearish FVG
        # -----------------------
        if (high_curr < low_prev) and (high_next < low_prev):
            fvg_records.append({
                "Ticker": ticker,
                "Date": idx_curr,
                "Type": "Bearish",
                "FVG_Low": max(high_curr, high_next),
                "FVG_High": low_prev,
                "Start_Time": idx_prev,
                "End_Time": idx_next
            })

    if fvg_records:
        fvg_df = pd.DataFrame(fvg_records)
        fvg_df.set_index("Date", inplace=True)
        return fvg_df
    else:
        return pd.DataFrame(columns=["Ticker", "Type", "FVG_Low", "FVG_High", "Start_Time", "End_Time"])


# In[6]:


# ==============================
# MAIN ROUTINE
# ==============================

def main():
    all_fvg_list = []

    for ticker in TICKERS:
        print(f"Downloading data for {ticker}...")
        data = yf.download(ticker, start=START_DATE, end=END_DATE, interval=INTERVAL, progress=False)

        if data.empty:
            print(f"  No data for {ticker}, skipping.")
            continue

        if isinstance(data.columns, pd.MultiIndex):
            data.columns = [c[0] for c in data.columns]

        print(f"  Detecting FVGs for {ticker}...")
        fvg_df = detect_fvgs(data, ticker)

        if not fvg_df.empty:
            all_fvg_list.append(fvg_df)
            print(f"  Found {len(fvg_df)} FVGs.")
        else:
            print("  No FVGs found.")

    if all_fvg_list:
        all_fvgs = pd.concat(all_fvg_list)
        all_fvgs = all_fvgs.reset_index()
        all_fvgs.to_csv(OUTPUT_CSV, index=False)
        print(f"\n✅ Saved results to {OUTPUT_CSV}")
        print(all_fvgs.head())
    else:
        print("\nNo FVGs detected for any ticker.")


# In[ ]:


if __name__ == "__main__":
    main()


# In[67]:


import datetime as dt
# ---------------------------------------------------------
# USER SETTINGS
# ---------------------------------------------------------
TICKER = "KAV.L"          # choose any ticker
START_DATE = "2025-12-22"
END_DATE   = "2025-12-22"

#END_DATE = datetime.date.today()
#START_DATE = END_DATE - datetime.timedelta(days=1)

start_dt = dt.datetime(2025, 12, 22, 9, 0) # 9:00 AM 
end_dt = dt.datetime(2025, 12, 22, 16, 30) # 4:30 PM

INTERVAL   = "1m"    #"1d"        # 1d, 1h, 5m, etc.


# In[68]:


# ---------------------------------------------------------
# DOWNLOAD DATA
# ---------------------------------------------------------
#df = yf.download(TICKER, start=START_DATE, end=END_DATE, interval=INTERVAL)
df = yf.download(TICKER, start=start_dt, end=end_dt, interval=INTERVAL)

# Ensure correct columns
df = df[["Open", "High", "Low", "Close"]].copy()
df = df.sort_index()


# In[69]:


# ---------------------------------------------------------
# DETECT FVGs
# ---------------------------------------------------------
bull_fvgs = []
bear_fvgs = []
#low_curr=99999999
#high_curr=-99999999
for i in range(1, len(df) - 1):
    idx_prev = df.index[i - 1]
    idx_curr = df.index[i]
    idx_next = df.index[i + 1]

    high_prev = df["High"].iloc[i - 1].item()
    low_curr  = df["Low"].iloc[i].item()
    low_next  = df["Low"].iloc[i + 1].item()

    low_prev  = df["Low"].iloc[i - 1].item()
    high_curr = df["High"].iloc[i].item()
    high_next = df["High"].iloc[i + 1].item()


    # -------------------------
    # ✅ Bullish FVG
    # -------------------------
    if (low_curr > high_prev) and (low_next > high_prev):
        fvg_low  = high_prev
        fvg_high = min(low_curr, low_next)
        bull_fvgs.append((idx_prev, idx_next, fvg_low, fvg_high, idx_curr))

    # -------------------------
    # ✅ Bearish FVG
    # -------------------------
    if (high_curr < low_prev) and (high_next < low_prev):
        fvg_high = low_prev
        fvg_low  = max(high_curr, high_next)
        bear_fvgs.append((idx_prev, idx_next, fvg_low, fvg_high, idx_curr))


# In[70]:


print(bear_fvgs)


# In[32]:


bull_fvgs = []
bear_fvgs = []

for i in range(1, len(df) - 1):
    idx_prev = df.index[i - 1]
    idx_curr = df.index[i]
    idx_next = df.index[i + 1]

    high_prev = df["High"].iloc[i - 1].item()
    low_curr  = df["Low"].iloc[i].item()
    low_next  = df["Low"].iloc[i + 1].item()

    low_prev  = df["Low"].iloc[i - 1].item()
    high_curr = df["High"].iloc[i].item()
    high_next = df["High"].iloc[i + 1].item()

    # Bullish FVG
    if (low_curr > high_prev) and (low_next > high_prev):
        fvg_low  = high_prev
        fvg_high = min(low_curr, low_next)
        bull_fvgs.append((idx_prev, idx_next, fvg_low, fvg_high, idx_curr))

    # Bearish FVG
    if (high_curr < low_prev) and (high_next < low_prev):
        fvg_high = low_prev
        fvg_low  = max(high_curr, high_next)
        bear_fvgs.append((idx_prev, idx_next, fvg_low, fvg_high, idx_curr))


# In[72]:


plt.figure(figsize=(14, 7))
plt.plot(df.index, df["Close"], label=f"{TICKER} Close Price", color="black")

# Plot bullish FVGs (green)
for start, end, low, high, label_time in bull_fvgs:
    plt.fill_between(df.loc[start:end].index, low, high,
                     color="green", alpha=0.25)
    plt.text(label_time, high, "Bull FVG", color="green", fontsize=8)

# Plot bearish FVGs (red)
for start, end, low, high, label_time in bear_fvgs:
    plt.fill_between(df.loc[start:end].index, low, high,
                     color="red", alpha=0.25)
    plt.text(label_time, high, "Bear FVG", color="red", fontsize=8)

plt.title(f"{TICKER} Price with Bullish & Bearish FVGs")
plt.xlabel("Date")
plt.ylabel("Price")
plt.grid(True, linestyle="--", alpha=0.5)
plt.legend()
plt.tight_layout()
plt.show()


# In[ ]:




