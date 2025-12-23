#!/usr/bin/env python



import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import datetime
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




