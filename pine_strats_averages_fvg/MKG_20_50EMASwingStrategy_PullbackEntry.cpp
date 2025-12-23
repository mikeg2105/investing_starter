// This Pine Script® code is subject to the terms of the Mozilla Public License 2.0 at https://mozilla.org/MPL/2.0/
// © mikeg2105

//@version=6
//strategy("My strategy", overlay=true, fill_orders_on_standard_ohlc = true)

//longCondition = ta.crossover(ta.sma(close, 14), ta.sma(close, 28))
//if (longCondition)
//    strategy.entry("My Long Entry Id", strategy.long)
//
//shortCondition = ta.crossunder(ta.sma(close, 14), ta.sma(close, 28))
//if (shortCondition)
//    strategy.entry("My Short Entry Id", strategy.short)
//@version=5
strategy("20/50 EMA Swing Strategy (Pullback Entry)",
     overlay=true,
     initial_capital=100000,
     default_qty_type=strategy.percent_of_equity,
     default_qty_value=2,   // 2% per full position (split into two 1% legs)
     commission_type=strategy.commission.percent,
     commission_value=0.01)


// === Inputs ===
lenFast   = input.int(20, "Fast EMA (Short-Term)")
lenSlow   = input.int(50, "Slow EMA (Medium-Term)")
lenTrend  = input.int(200, "Trend EMA (Higher TF Filter)")
swingLen  = input.int(5, "Swing Low Lookback Bars")
riskRR    = input.float(2.0, "First Target R Multiple", step=0.5)


// === EMAs ===
emaFast  = ta.ema(close, lenFast)
emaSlow  = ta.ema(close, lenSlow)
emaTrend = ta.ema(close, lenTrend)


// === Plot EMAs ===
plot(emaFast, color=color.new(color.teal, 0), title="20 EMA")
plot(emaSlow, color=color.new(color.orange, 0), title="50 EMA")
plot(emaTrend, color=color.new(color.purple, 0), title="200 EMA")


// === Bullish Conditions ===
// Trend filter: price above 200 EMA
trendBull = close > emaTrend


// Momentum shift: 20 EMA above 50 EMA
bullCrossCond  = ta.crossover(emaFast, emaSlow)    // actual cross
bullRegimeCond = emaFast > emaSlow                 // sustained regime


// Pullback condition: price touching or slightly below 20 EMA
pullbackCond = low <= emaFast and close >= emaFast


// Simple bullish confirmation: bullish close (up bar)
bullCandle = close > open


// Only long when in bullish regime and trend filter OK
setupLong = trendBull and bullRegimeCond


// === Swing Low Stop Logic ===
// Use recent swing low as stop basis
swingLowPrice = ta.lowest(low, swingLen)


// In case swing low equals current low, can still use it; add small buffer
stopBufferPerc = input.float(0.003, "Stop Buffer (%)", step=0.001)
stopLong = swingLowPrice * (1 - stopBufferPerc)


// Risk per share in price terms
riskPerShare = close - stopLong


// === Entry Condition ===
// We require:
// - bullish regime (20 > 50)
// - trend filter (price > 200)
// - pullback to 20 EMA
// - bullish candle after pullback
entryLong = setupLong and pullbackCond and bullCandle


// Only enter if riskPerShare is positive and not tiny
minRisk = syminfo.mintick * 3
validRisk = riskPerShare > minRisk


// === Position Management ===
inLong = strategy.position_size > 0


// We will enter two legs, each 50% of desired size, to simulate partial profits
if (entryLong and not inLong and validRisk)
    // Leg 1 (for 2R target)
    //strategy.entry("Long_TP", strategy.long, qty_percent=1.0)
    strategy.entry("Long_TP", strategy.long)
    // Leg 2 (runner)
    //strategy.entry("Long_Run", strategy.long, qty_percent=1.0)
    //strategy.entry("Long_Run", strategy.long, qty_percent=1.0)


// Calculate 2R target based on current close and risk
tpPrice = close + riskPerShare * riskRR


// --- Exits ---
// Leg 1: take profit at 2R, stop at initial stop
strategy.exit("Exit_TP", "Long_TP", stop=stopLong, limit=tpPrice)


// Leg 2: runner
// Base stop at initial stop; then we can tighten later logically
// We will tighten when price closes below 20 EMA or 50 EMA or regime ends
baseStopRun = stopLong


// Trail: if price has advanced, you could trail below 50 EMA
// Here a simple rule: if close well above entry (e.g. > 1.5R), use 50 EMA as a soft stop
entryPrice = strategy.position_avg_price
unrealizedR = (close - entryPrice) / riskPerShare


runnerStop = baseStopRun


// If we are up at least 1.5R, trail by 50 EMA - small buffer
trailBufferPerc = input.float(0.002, "Runner Trail Buffer (%)", step=0.001)
useTrail = unrealizedR >= 1.5


if useTrail
    runnerStop := math.max(baseStopRun, emaSlow * (1 - trailBufferPerc))


// Hard exit signals for runner:
// 1) Close below 50 EMA
// 2) Opposite EMA crossover (20 < 50)
runnerExitSignal = close < emaSlow or ta.crossunder(emaFast, emaSlow)


// If signal triggers, exit at market (stop above market to force immediate)
if runnerExitSignal and inLong
    strategy.exit("Exit_Run", "Long_Run", stop=close * 0.999)
else
    // Otherwise, maintain trailing stop
    strategy.exit("Exit_Run", "Long_Run", stop=runnerStop)
