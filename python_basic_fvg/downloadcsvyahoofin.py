#!/usr/bin/env python
# coding: utf-8

# In[19]:


import yfinance as yf
import datetime
import pandas as pd
import matplotlib.pyplot as plt
import mplfinance as mpf




# In[20]:


# Define ticker symbol for Abrdn plc (formerly Aberdeen Group)
ticker = "ABDN.L"

# Define date range (last 5 years)
end_date = datetime.date.today()
start_date = end_date - datetime.timedelta(days=5*365)

# Specify start and end dates manually
#start_date = "2020-01-01"   # <-- change this to any date you want
#end_date   = "2025-01-01"   # <-- change this to any date you want



# In[21]:


# Download monthly data
data = yf.download(ticker, start=start_date, end=end_date, interval="1mo")

# Save to CSV
data.to_csv("Aberdeen_ABDN_monthly.csv")

print("CSV file saved as Aberdeen_ABDN_monthly.csv")


# In[22]:


# Calculate swing-trading indicators on the 'Close' price
data["EMA_8"]   = data["Close"].ewm(span=8, adjust=False).mean()
data["SMA_20"]  = data["Close"].rolling(window=20).mean()
data["SMA_200"] = data["Close"].rolling(window=200).mean()




# In[23]:


# Save to CSV
data.to_csv("Aberdeen_ABDN_monthlywithEMAandSMA.csv")

print("CSV file saved as Aberdeen_ABDN_monthly  withEMAandSMA.csv")


# In[6]:


# --- Plotting ---
plt.figure(figsize=(12,6))
plt.plot(data.index, data["Close"], label="Close Price", color="black", linewidth=1.5)
plt.plot(data.index, data["EMA_8"], label="8 EMA", color="red", linewidth=1.2)
plt.plot(data.index, data["SMA_20"], label="20 SMA", color="blue", linewidth=1.2)
plt.plot(data.index, data["SMA_200"], label="200 SMA", color="green", linewidth=1.2)

# --- Chart styling ---
plt.title("Abrdn plc (ABDN.L) with 8 EMA, 20 SMA, 200 SMA")
plt.xlabel("Date")
plt.ylabel("Price (GBP)")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.6)

plt.show()


# In[18]:


#import pandas as pd
#import mplfinance as mpf

# Explicit column names
cols = ["Date","Close","High","Low","Open","Volume","EMA_8","SMA_20","SMA_200"]

# Skip the first two header lines (Price..., Ticker...)
data = pd.read_csv(
    "Aberdeen_ABDN_monthlywithEMAandSMA.csv",
    skiprows=2,      # skip 'Price,...' and 'Ticker,...'
    names=cols,      # set correct column names
    header=0
)

# Parse Date and set index
data["Date"] = pd.to_datetime(data["Date"])
data = data.set_index("Date")

# Recalculate indicators if needed
if "EMA_8" not in data.columns:
    data["EMA_8"] = data["Close"].ewm(span=8, adjust=False).mean()
if "SMA_200" not in data.columns:
    data["SMA_200"] = data["Close"].rolling(window=200).mean()

# Prepare addplots safely
addplots = []
if data["EMA_8"].dropna().size > 0:
    addplots.append(mpf.make_addplot(data["EMA_8"], color="red", width=1.2))
if data["SMA_200"].dropna().size > 0:
    addplots.append(mpf.make_addplot(data["SMA_200"], color="green", width=1.2))

# Plot candlestick chart
mpf.plot(
    data,
    type="candle",
    style="yahoo",
    title="Abrdn plc (ABDN.L) Candlestick with 8 EMA & 200 SMA",
    ylabel="Price (GBP)",
    addplot=addplots,
    volume=True,
    figsize=(12,6)
)


# In[ ]:




