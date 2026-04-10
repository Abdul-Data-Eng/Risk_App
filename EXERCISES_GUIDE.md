# Dummy Risk App - Exercises Guide

## Overview

This guide explains each exercise implementation in detail, including the calculation logic, key design decisions, and interview talking points.

---

## 1. Book Valuation (`book.py`)

### Purpose
Calculate the total mark-to-market (MtM) value of a trading book and break it down by ticker and position direction.

### Calculation Logic

For each trade:
- **Equities**: `MtM = signed_quantity × spot_price`
- **Options**: `MtM = signed_quantity × 100 × spot_price`
  - Where `signed_quantity = quantity` if BUY, else `-quantity`
- **Contract Size**: Options have 100 shares per contract (per README assumptions)

Aggregate by ticker, compute net direction (LONG/SHORT/FLAT), and print summary.

### Key Implementation Details

```python
direction = 1 if trade.buy_sell == BuySell.BUY else -1
spot = spot_data.get_spot(trade.ticker)
multiplier = 100 if trade.is_option else 1
mtm = direction * trade.quantity * multiplier * spot
```

### Output Example
```
--- Portfolio Mark-to-Market ---
TM   : $  -36,270.00 | Direction: SHORT
ASML : $   86,445.00 | Direction: LONG
TOTAL BOOK MTM: $1,432,686.50
```

### Key Points
- "I aggregate trades by ticker to get position-level exposure"
- "Trade direction (BUY/SELL) is critical - it inverts the quantity sign"
- "Options have a 100-share contract multiplier by market convention"
- "Positive MtM = profit, negative = loss on that position"

---

## 2. Delta Hedging (`hedge.py`)

### Purpose
Calculate net delta exposure per ticker and recommend hedge quantities to achieve delta neutrality.

### Calculation Logic

For each trade:
- **Equities**: `delta = signed_quantity` (delta = 1 per share)
- **Options**: `delta = Black-Scholes_delta × 100 × signed_quantity`

Time to expiry: `(trade.expiry - VALUATION_DATE).days / 365.25`

Aggregate net delta by ticker, recommend opposite quantity to hedge.

### Key Implementation Details

```python
signed_qty = trade.quantity if trade.buy_sell == BuySell.BUY else -trade.quantity

if trade.is_option:
    time_to_expiry_years = (trade.expiry - VALUATION_DATE).days / 365.25
    delta = option_pricer(spot, strike, time_to_expiry_years, option_type).delta * 100 * signed_qty
else:
    delta = signed_qty  # Equity: delta = 1

# Recommendation: short opposite quantity
hedge_required = -net_delta
```

### Output Example
```
--- Delta Exposure per Ticker ---
TM: Net Delta 570.22 | Recommended Hedge: -570.22 shares
NVDA: Net Delta 853.70 | Recommended Hedge: -853.70 shares
```

### Critical Design Decision: Signed Quantity for Options

**Wrong (Common Mistake)**:
```python
delta = option_pricer(...).delta * 100 * trade.quantity  # Always positive!
```

**Correct**:
```python
delta = option_pricer(...).delta * 100 * signed_qty  # Respects BUY/SELL
```

A **short PUT** (SELL) has positive delta exposure (you benefit if price goes up). Without signing, the code would incorrectly show negative delta.

### Key Points
- "Delta measures directional exposure per $1 move in underlying"
- "Equities have delta = 1; options require Black-Scholes to compute delta"
- "Short options flip the delta sign - critical for correct hedging"
- "Time decay (theta) and volatility (vega) are secondary Greeks beyond delta"
- "Delta hedging is a continuous process - Greeks change as spot/time changes"

---

## 3. Spot Shock (`spot_shock.py`)

### Purpose
Apply a spot price stress (e.g., -5%) to net-long positions and identify the ticker with the worst loss.

### Calculation Logic

1. Calculate net quantity per ticker:
   - `net_qty = signed_quantity × multiplier` (100 for options, 1 for equities)
   
2. For each net-long ticker (net_qty > 0):
   - `loss = net_qty × spot × (spot_stress / 100)`
   - Example: 1,240 shares × $498 × (-0.05) = -$30,876

3. Find ticker with minimum (most negative) loss.

### Key Implementation Details

```python
for trade in trades:
    signed_qty = trade.quantity if trade.buy_sell == BuySell.BUY else -trade.quantity
    multiplier = 100 if trade.is_option else 1
    ticker_exposure[ticker] += signed_qty * multiplier

# Apply stress only to net-long tickers
if net_qty > 0:
    loss = net_qty * spot * (spot_stress / 100.0)
    if loss < worst_loss:  # More negative = worse
        worst_loss = loss
        worst_ticker = ticker
```

### Output Example
```
Worst Loss: NVDA with a loss of -30,876.00
```

### Key Points
- "Stress testing identifies concentration risk in the book"
- "Only stress net-long positions - short positions benefit from price drops"
- "Default -5% stress mimics a mild market move"
- "Worst loss reveals the portfolio's highest sensitivity to a particular ticker"

---

## 4. Country Spot Shock (`country_spot_shock.py`)

### Purpose
Evaluate worst-case losses for each country under pre-defined stress scenarios.

### Stress Scenarios

| Country | Up Shock | Down Shock |
|---------|----------|------------|
| GB, DE  | +5%      | -10%       |
| FR      | +15%     | -10%       |
| JP      | +10%     | -15%       |
| Others  | +1%      | -1%        |

### Calculation Logic

For each trade:
1. Get country-specific shock from lookup table
2. Compute current value: `val = signed_qty × multiplier × spot`
3. Test both shocks:
   - `loss_up = val × (up_pct / 100)`
   - `loss_down = val × (-down_pct / 100)`
4. Take worst case: `min(loss_up, loss_down, 0)`
5. Aggregate by country

### Key Implementation Details

```python
shock = COUNTRY_SPOT_SHOCKS_PCT.get(trade.country, DEFAULT_COUNTRY_SPOT_SHOCK_PCT)
current_val = signed_qty * multiplier * spot

loss_up = current_val * (shock.up_pct / 100.0)
loss_down = current_val * (-shock.down_pct / 100.0)
worst_case = min(loss_up, loss_down, 0.0)  # Most negative = worst
```

### Output Example
```
Country: JP | Total Scenario Loss: -24,784.50
Country: US | Total Scenario Loss: -18,826.25
```

### Key Points
- "Geopolitical risk varies by country - asymmetric shocks reflect market expectations"
- "JP has higher down-shock (15%) due to export sensitivity"
- "FR has higher up-shock (15%) due to luxury goods and tech sector concentration"
- "Aggregating by country reveals concentration risk by geography"

---

## 5. Realized Volatility (`realized_vol.py`)

### Purpose
Calculate historical volatility from price data and price options using that volatility.

### Calculation Logic

For each option trade:

1. Load historical prices from `ticker_spot_history.csv`
2. Compute log returns: `log_returns = diff(log(prices))`
3. Annualize volatility: `realized_vol = std(log_returns) × √252`
   - 252 trading days per year
4. Use realized vol in Black-Scholes pricing:
   - `option_pricer(spot, strike, time_to_expiry, option_type, volatility=realized_vol)`

### Key Implementation Details

```python
prices = history.get_history(trade.ticker)
if len(prices) > 2:
    log_returns = np.diff(np.log(prices))
    realized_vol = np.std(log_returns) * np.sqrt(_TRADING_DAYS_PER_YEAR)
else:
    realized_vol = 0.20  # Default: 20% (implied vol fallback)

time_to_expiry_years = (trade.expiry - VALUATION_DATE).days / 365.25
price = option_pricer(spot, strike, time_to_expiry_years, 
                      option_type, volatility=realized_vol).pv
```

### Output Example
```
Ticker: SAN | Realized Vol: 4.39% | Option Price: 0.29
Ticker: NVDA | Realized Vol: 7.84% | Option Price: 28.63
```

### Manual Verification Example (SAN)

Historical prices: [5.326606, 5.348445, 5.353794, 5.336126, 5.350000]

Log returns: [0.409%, 0.100%, -0.331%, 0.260%]

Std of log returns: 0.277%

Annualized vol: 0.277% × √252 ≈ 4.39%

### Key Points
- "Realized vol uses historical data; implied vol comes from market prices"
- "Short history → use 20% default (prevents overfitting)"
- "Log returns are scale-invariant, making them ideal for volatility"
- "√252 annualization assumes trading days, not calendar days"
- "Volatility clustering (GARCH), mean reversion ignored in simple realized vol"

---

## Critical Design Decisions & Common Mistakes

### 1. Trade Direction Matters Everywhere

**Wrong**:
```python
mtm = trade.quantity * spot  # Ignores SELL direction
```

**Correct**:
```python
direction = 1 if trade.buy_sell == BuySell.BUY else -1
mtm = direction * trade.quantity * spot
```

**Impact**: Short positions show wrong sign (profit as loss, vice versa).

### 2. Option Contract Multiplier

**Wrong**:
```python
mtm = trade.quantity * spot  # Missing 100x multiplier
# A 1-contract short put: -1 × $100 = -$100 loss (way off!)
```

**Correct**:
```python
multiplier = 100 if trade.is_option else 1
mtm = direction * trade.quantity * multiplier * spot
# A 1-contract short put: -1 × 100 × $100 × spot (correct P&L scale)
```

### 3. Consistent Valuation Date

**Wrong**:
```python
time_to_expiry = (trade.expiry - date.today()).days / 365.25
# Changes every day → different Greeks every day → non-reproducible
```

**Correct**:
```python
from risk.valuation import VALUATION_DATE  # 2026-03-30
time_to_expiry = (trade.expiry - VALUATION_DATE).days / 365.25
# Fixed point in time → reproducible, consistent across all exercises
```

### 4. Signed Quantity for Options (The Hidden Trap)

**Wrong**:
```python
delta = option_pricer(...).delta * 100 * trade.quantity
# SELL PUT: -0.47 × 100 × 6 = -282 (wrong sign!)
# Should be positive (short PUT is delta-positive)
```

**Correct**:
```python
signed_qty = trade.quantity if trade.buy_sell == BuySell.BUY else -trade.quantity
delta = option_pricer(...).delta * 100 * signed_qty
# SELL PUT: -0.47 × 100 × -6 = +282 (correct!)
```

---

## CLI Usage

```bash
# Book valuation
python main.py book

# Delta hedging
python main.py hedge

# Spot shock (default -5%)
python main.py spot-shock
python main.py spot-shock --spot-stress -10.0

# Country stress scenarios
python main.py country-spot-shock

# Realized volatility pricing
python main.py realized-vol
```

---


## Expected Output Summary

| Exercise | Key Output | Example |
|----------|-----------|---------|
| book | Total book MtM + per-ticker breakdown | $1,432,686.50 total |
| hedge | Net delta + hedge recommendation | TM: +570.22 delta → hedge -570.22 shares |
| spot-shock | Worst loss ticker | NVDA: -$30,876 |
| country-shock | Loss per country | JP: -$24,784.50 |
| realized-vol | Vol + option price | SAN: 4.39% vol → $0.29 price |

---

## Code Quality Checklist

- ✅ All trades respect BUY/SELL sign
- ✅ Options use 100x contract multiplier
- ✅ All time-to-expiry uses VALUATION_DATE
- ✅ Greeks computed with signed quantities
- ✅ No price-dependent divisions (avoid division-by-zero)
- ✅ Aggregation matches exercise intent (ticker vs. country vs. overall)
- ✅ Output is clear and audit-able

---


