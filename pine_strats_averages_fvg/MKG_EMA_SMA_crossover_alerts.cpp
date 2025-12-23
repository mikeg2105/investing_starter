/ This Pine Script® code is subject to the terms of the Mozilla Public License 2.0 at https://mozilla.org/MPL/2.0/
// © mikeg2105
//How It Works
//- Plots:
//- 8 EMA = red line
//- 20 SMA = blue line
//- 200 SMA = green line
//- Alerts:
//- Trigger when the 8 EMA crosses above/below the 20 SMA or 200 SMA.
//- Messages clearly state whether it’s a bullish or bearish setup.


//How to Use in TradingView
//- Copy the script into the Pine Editor.
//- Click Add to Chart.
//- Open the Alerts panel (clock icon).
//- Choose Condition → EMA/SMA Combo with Alerts.
//- Select the specific alert you want (e.g., “Bullish Cross 8 EMA > 20 SMA”).
//- Set notification type (popup, email, app push).
//
//👉 This way, you’ll be automatically notified when short-term momentum (8 EMA) shifts relative to medium (20 SMA) or long-term (200 SMA) trends — classic swing trade triggers.

//@version=5
indicator("EMA/SMA Combo with Alerts", overlay=true)

// Define inputs
emaLength   = input.int(8,   title="EMA Length")
sma20Length = input.int(20,  title="20 SMA Length")
sma200Length= input.int(200, title="200 SMA Length")

// Calculate moving averages
ema8   = ta.ema(close, emaLength)
sma20  = ta.sma(close, sma20Length)
sma200 = ta.sma(close, sma200Length)

// Plot them with colors
plot(ema8,   title="8 EMA",   color=color.red,   linewidth=2)
plot(sma20,  title="20 SMA",  color=color.blue,  linewidth=2)
plot(sma200, title="200 SMA", color=color.green, linewidth=2)

// --- Alerts Section ---
// Crosses between 8 EMA and 20 SMA
bullCross20 = ta.crossover(ema8, sma20)
bearCross20 = ta.crossunder(ema8, sma20)

alertcondition(bullCross20, title="Bullish Cross 8 EMA > 20 SMA", 
     message="Bullish setup: 8 EMA crossed above 20 SMA")
alertcondition(bearCross20, title="Bearish Cross 8 EMA < 20 SMA", 
     message="Bearish setup: 8 EMA crossed below 20 SMA")

// Crosses between 8 EMA and 200 SMA
bullCross200 = ta.crossover(ema8, sma200)
bearCross200 = ta.crossunder(ema8, sma200)

alertcondition(bullCross200, title="Bullish Cross 8 EMA > 200 SMA", 
     message="Bullish setup: 8 EMA crossed above 200 SMA")
alertcondition(bearCross200, title="Bearish Cross 8 EMA < 200 SMA", 
     message="Bearish setup: 8 EMA crossed below 200 SMA")

