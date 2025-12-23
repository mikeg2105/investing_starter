//Created by user Michael Griffiths
//Long EMA = Dots, Short EMA = Line
//If Short EMA is ABOVE Long EMA = Lime Color, If Short EMA is BELOW Long EMA = Red Color
//study(title="MKG_8EMA_200SMA_20SMA", shorttitle="_MKG_EMASMA-Trend", overlay=true)
//@version=5
indicator("EMA Combo 20 50 200", overlay=true)

// Define inputs
ema20Length = input.int(20, title="20 EMA Length")
ema50Length = input.int(50, title="50 EMA Length")
ema200Length = input.int(200, title="200 EMA Length")

// Calculate moving averages
ema20 = ta.ema(close, ema20Length)
ema50 = ta.ema(close, ema50Length)
ema200 = ta.ema(close, ema200Length)

// Plot them with colors
plot(ema20,  title="20 EMA",  color=color.red,   linewidth=2)
plot(ema50, title="50 EMA", color=color.blue,  linewidth=2)
plot(ema200,title="200 EMA",color=color.green, linewidth=2)

//How to Use It
//- 8 EMA (red): Short-term momentum.
//- 20 SMA (blue): Medium-term trend filter.
//- 200 SMA (green): Long-term bias.
//- Together, they give you a layered view:
//- Price above all three → strong bullish trend.
//- Price below all three → strong bearish trend.
//- Crossovers between them often mark swing trade opportunities.
