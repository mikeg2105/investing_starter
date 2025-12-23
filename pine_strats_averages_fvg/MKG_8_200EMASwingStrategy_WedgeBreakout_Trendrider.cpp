// This Pine Script® code is subject to the terms of the Mozilla Public License 2.0 at https://mozilla.org/MPL/2.0/
// © mikeg2105

//@version=6
//strategy("My strategy", overlay=true, fill_orders_on_standard_ohlc = true)

//longCondition = ta.crossover(ta.sma(close, 14), ta.sma(close, 28))
//if (longCondition)
//    strategy.entry("My Long Entry Id", strategy.long)

//shortCondition = ta.crossunder(ta.sma(close, 14), ta.sma(close, 28))
//if (shortCondition)
//    strategy.entry("My Short Entry Id", strategy.short)

//@version=5
strategy("8 EMA + 200 SMA Wedge Breakout Trend Rider",
     overlay=true,
     initial_capital=100000,
     default_qty_type=strategy.percent_of_equity,
     default_qty_value=2,      // 2% equity per full position
     commission_type=strategy.commission.percent,
     commission_value=0.01)

// === Inputs ===
lenFast    = input.int(8,   "Fast EMA (Trend Rider)")
lenTrend   = input.int(200, "Long-Term SMA (Trend Filter)")
consolBars = input.int(10,  "Consolidation Lookback (bars)")
maxRangeP  = input.float(3, "Max Consol Range % (tightness)", step=0.5)
riskRR     = input.float(2, "First Target R Multiple", step=0.5)

swingLen    = input.int(5, "Swing Low Lookback")
stopBufPct  = input.float(0.003, "Stop Buffer (%)", step=0.001)
trailBufPct = input.float(0.002, "Trail Buffer (%)", step=0.001)

// === MA calculations ===
emaFast  = ta.ema(close, lenFast)
smaTrend = ta.sma(close, lenTrend)

// Plot MAs
plot(emaFast,  color=color.new(color.teal, 0),   title="8 EMA")
plot(smaTrend, color=color.new(color.purple, 0), title="200 SMA")

// === Trend filter: strong uptrend ===
// Price well above 200 SMA, and 200 SMA rising
strongTrend = close > smaTrend * 1.05 and smaTrend > smaTrend[5]

// === "Hugging 8 EMA" condition ===
hugThreshPct = input.float(1.5, "Max Distance from 8 EMA (%)", step=0.1)
distFrom8Pct = math.abs(close - emaFast) / emaFast * 100
hugging8     = close >= emaFast and distFrom8Pct <= hugThreshPct

// === Consolidation / wedge approximation ===
highestHigh = ta.highest(high, consolBars)
lowestLow   = ta.lowest(low, consolBars)
rangePct    = (highestHigh - lowestLow) / lowestLow * 100

tightRange   = rangePct <= maxRangeP
above200     = lowestLow > smaTrend
consolidating = tightRange and above200 and hugging8

// === Breakout condition ===
breakoutLevel = highestHigh
breakoutCond  = consolidating[1] and close > breakoutLevel[1]

// Strong close (upper 30% of bar)
barRange = high - low
barPos   = barRange > 0 ? (close - low) / barRange * 100 : 0
strongClose = barPos >= 70

entryLongCond = strongTrend and breakoutCond and strongClose

// === Stop-loss logic ===
swingLowPrice = ta.lowest(low, swingLen)
rawStop       = swingLowPrice * (1 - stopBufPct)
stopLong      = rawStop

riskPerShare = close - stopLong
minRisk      = syminfo.mintick * 3
validRisk    = riskPerShare > minRisk

inLong = strategy.position_size > 0

// === Entry ===
if (entryLongCond and not inLong and validRisk)
    strategy.entry("Long", strategy.long)

// === Targets ===
tpPrice = close + riskPerShare * riskRR

// === Exits ===
// 1) Partial take profit at 2R
strategy.exit("TP_2R", "Long", stop=stopLong, limit=tpPrice, qty_percent=50)

// 2) Runner managed via 8 EMA behaviour
entryPrice  = strategy.position_avg_price
unrealizedR = inLong and riskPerShare > 0 ? (close - entryPrice) / riskPerShare : 0

// Base stop
runnerStop = stopLong

// After 1.5R, trail under 8 EMA
useTrail = unrealizedR >= 1.5

if useTrail
    emaStop = emaFast * (1 - trailBufPct)
    runnerStop := math.max(stopLong, emaStop)
else
    runnerStop := stopLong

// Hard exit: character change (close below 8 EMA) or failed breakout
hardExit = close < emaFast or close < breakoutLevel

if hardExit and inLong
    // force exit near market
    strategy.exit("RunnerExit", "Long", stop=close * 0.999, qty_percent=50)
else
    // trailing runner
    strategy.exit("RunnerTrail", "Long", stop=runnerStop, qty_percent=50)

// === Visual helpers ===
plotshape(entryLongCond, title="Breakout Entry",
     style=shape.triangleup, color=color.new(color.lime, 0),
     location=location.belowbar, size=size.tiny, text="▲")

bgcolor(consolidating ? color.new(color.teal, 90) : na)