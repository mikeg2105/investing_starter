//Long EMA = Dots, Short EMA = Line
//If Short EMA is ABOVE Long EMA = Lime Color, If Short EMA is BELOW Long EMA = Red Color
//study(title="MKG_8EMA_200SMA_20SMA", shorttitle="_MKG_EMASMA-Trend", overlay=true)
//@version=5
indicator("EMA/SMA Combo", overlay=true)

// Define inputs
emaLength = input.int(8, title="EMA Length")
sma20Length = input.int(20, title="20 SMA Length")
sma200Length = input.int(200, title="200 SMA Length")

// Calculate moving averages
ema8 = ta.ema(close, emaLength)
sma20 = ta.sma(close, sma20Length)
sma200 = ta.sma(close, sma200Length)

// Plot them with colors
plot(ema8,  title="8 EMA",  color=color.red,   linewidth=2)
plot(sma20, title="20 SMA", color=color.blue,  linewidth=2)
plot(sma200,title="200 SMA",color=color.green, linewidth=2)

//How to Use It
//- 8 EMA (red): Short-term momentum.
//- 20 SMA (blue): Medium-term trend filter.
//- 200 SMA (green): Long-term bias.
//- Together, they give you a layered view:
//- Price above all three → strong bullish trend.
//- Price below all three → strong bearish trend.
//- Crossovers between them often mark swing trade opportunities.
