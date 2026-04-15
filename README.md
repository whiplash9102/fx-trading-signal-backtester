# FX Backtester

A modular FX trading strategy backtesting framework built in Python, covering data collection, signal generation, portfolio simulation, and performance evaluation across multiple currency pairs.

---

## Project Structure

```
fx_backtester/
├── data/
│   ├── fx_prices.csv        # Daily FX price data (5 pairs, 2020–present)
│   └── rates_daily.csv      # Daily interest rates from FRED (USD, EUR, JPY)
├── 01_data.ipynb            # Data collection & cleaning
├── 02_Trading_Strategies.ipynb  # Strategy signal exploration
├── 03_backtest_engige.ipynb # Backtest engine & portfolio simulation
├── 04_metrics.ipynb         # Performance metrics & heatmaps
├── kit.py                   # Core strategy & metric functions
├── monitor.py               # Live FX dashboard (Streamlit)
└── generate_report.py       # Word report generator
```

---

## Notebooks

### `01_data.ipynb` — Data Collection
- Downloads FX price data via **yfinance** for 5 pairs: `EURUSD`, `USDJPY`, `GBPUSD`, `USDBRL`, `USDTRY`
- Downloads interest rate data from **FRED** via `pandas_datareader`:
  - `USD_rate` — US Federal Funds Rate
  - `EUR_rate` — ECB Deposit Facility Rate
  - `JPY_rate` — Bank of Japan Policy Rate
- Saves cleaned outputs to `data/fx_prices.csv` and `data/rates_daily.csv`

> **Run this first** before any other notebook.

---

### `02_Trading_Strategies.ipynb` — Strategy Exploration
- Demonstrates and visualises all three strategy signals from `kit.py`
- Plots signals on top of price series for qualitative review

---

### `03_backtest_engige.ipynb` — Backtest Engine
- Portfolio simulation: applies strategy signals to price returns
- Tracks equity curves, drawdown profiles, and trade-level statistics
- Benchmarks each strategy against Buy & Hold

---

### `04_metrics.ipynb` — Performance Metrics

Evaluates all strategies on **3 pairs with valid interest rate data**:

| Pair   | Foreign rate used       |
|--------|-------------------------|
| EURUSD | EUR_rate (ECB)          |
| USDJPY | JPY_rate (BoJ)          |
| GBPUSD | EUR_rate (proxy)        |

> `USDBRL` and `USDTRY` are excluded — no BRL or TRY rate available in `rates_daily.csv`.

**Contents:**
- Signal generation charts for all 3 pairs
- **Time-varying Sharpe ratio** — uses daily `USD_rate / 100 / 252` as risk-free rate (not a fixed constant)
- Max Drawdown, Win Rate, Profit Factor
- Cross-pair × strategy comparison heatmaps and bar charts
- Equity curves for all strategies vs Buy & Hold
- **MA parameter sweep heatmap** — grid search over fast (5–40) × slow (20–100) windows

---

## Core Module — `kit.py`

All reusable strategy and metric functions live here.

### Strategy Functions

| Function | Description |
|---|---|
| `ma_crossover(prices, fast, slow)` | +1 when fast MA > slow MA, -1 otherwise |
| `rsi_mean_reversion(prices, period, oversold, overbought)` | +1 when RSI < oversold, -1 when RSI > overbought |
| `carry_trade(rate_foreign, rate_usd, threshold)` | +1 when rate differential > threshold, -1 when < -threshold |

### Metric Functions

| Function | Description |
|---|---|
| `sharpe_ratio(returns, rf=0.05)` | Annualised Sharpe ratio (scalar rf) |
| `max_drawdown(returns)` | Maximum peak-to-trough loss |
| `win_rate(returns)` | Fraction of active days with positive return |
| `profit_factor(returns)` | Gross gains / gross losses |

> In `04_metrics.ipynb`, a local `sharpe_tv()` helper extends `sharpe_ratio` to accept a **time-varying** risk-free rate series from `rates_daily.csv`.

---

## Live Dashboard — `monitor.py`

Interactive Streamlit dashboard for cross-asset FX monitoring.

### How to Run

```bash
# Always use streamlit run — NOT python monitor.py
streamlit run monitor.py
```

Opens at **http://localhost:8501**

### Dashboard Charts

| Chart | Description |
|---|---|
| Chart 1 | Fed vs ECB rate spread overlaid with EUR/USD price |
| Chart 2 | VIX risk-off indicator vs USD/TRY & USD/BRL |
| Chart 3 | Rolling pairwise correlation (adjustable window, pair selector) |

### Sidebar Controls
- **Date range** — slice all charts to a custom period
- **Rolling window** — adjust correlation lookback (30–252 days)

### Dependencies
```bash
pip install streamlit plotly yfinance pandas numpy
```

---

## Data Files

### `data/fx_prices.csv`
| Column  | Description              |
|---------|--------------------------|
| EURUSD  | Euro / US Dollar         |
| USDJPY  | US Dollar / Japanese Yen |
| GBPUSD  | British Pound / US Dollar|
| USDBRL  | US Dollar / Brazilian Real |
| USDTRY  | US Dollar / Turkish Lira |

Daily frequency, 2020-01-01 to present.

### `data/rates_daily.csv`
| Column    | Source | Description                    |
|-----------|--------|--------------------------------|
| USD_rate  | FRED   | US Federal Funds Rate (% p.a.) |
| EUR_rate  | FRED   | ECB Deposit Facility Rate (% p.a.) |
| JPY_rate  | FRED   | Bank of Japan Policy Rate (% p.a.) |

> No BRL or TRY rates are available — Carry Trade is disabled for `USDBRL` and `USDTRY` in `04_metrics.ipynb`.

---

## Environment Setup

```bash
conda activate final_project
pip install yfinance pandas_datareader seaborn streamlit plotly
```

### Recommended Run Order

```
01_data.ipynb          ← generates CSVs in data/
02_Trading_Strategies.ipynb
03_backtest_engige.ipynb
04_metrics.ipynb
streamlit run monitor.py
```
