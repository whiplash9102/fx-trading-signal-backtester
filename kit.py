import pandas as pd
import numpy as np


# MA Crossover
def ma_crossover(prices, fast=20, slow=50):
    """
    Generate trading signals using a Moving Average (MA) Crossover strategy.

    Computes a fast and a slow simple moving average of the given price series.
    - When the fast MA crosses above the slow MA  → long signal  (+1)
    - When the fast MA crosses below the slow MA  → short signal (-1)
    - Otherwise                                   → neutral      ( 0)

    The signal is shifted forward by one bar to avoid look-ahead bias,
    meaning today's signal is based on yesterday's MAs.

    Parameters
    ----------
    prices : pd.Series
        Time series of asset prices (e.g. daily closing prices).
    fast : int, optional
        Window length for the fast moving average. Default is 20.
    slow : int, optional
        Window length for the slow moving average. Default is 50.

    Returns
    -------
    pd.Series
        Series of trading signals (+1, -1, or 0), shifted by one period.
    """
    fast_ma = prices.rolling(fast).mean()
    slow_ma = prices.rolling(slow).mean()

    signal = pd.Series(0, index=prices.index)
    signal[fast_ma > slow_ma] = 1   # fast above slow → uptrend → long
    signal[fast_ma < slow_ma] = -1  # fast below slow → downtrend → short

    return signal.shift(1).fillna(0)


# RSI Mean Reversion
def rsi_mean_reversion(prices, period=14, oversold=30, overbought=70):
    """
    Generate trading signals based on the Relative Strength Index (RSI).

    Calculates RSI using an exponentially-weighted moving average (EWM) of
    daily gains and losses.
    - RSI below `oversold`   → market is cheap / oversold  → long  (+1)
    - RSI above `overbought` → market is expensive / overbought → short (-1)
    - Otherwise              → neutral (0)

    The signal is shifted forward by one bar to avoid look-ahead bias.

    Parameters
    ----------
    prices : pd.Series
        Time series of asset prices.
    period : int, optional
        Lookback window for RSI calculation. Default is 14.
    oversold : float, optional
        RSI level below which the market is considered oversold. Default is 30.
    overbought : float, optional
        RSI level above which the market is considered overbought. Default is 70.

    Returns
    -------
    pd.Series
        Series of trading signals (+1, -1, or 0), shifted by one period.
    """
    delta = prices.diff()
    gain = delta.clip(lower=0)   # keep only up-days (positive price changes)
    loss = -delta.clip(upper=0)  # keep only down-days (flip sign to positive)

    avg_gain = gain.ewm(com=period - 1, min_periods=period).mean()
    avg_loss = loss.ewm(com=period - 1, min_periods=period).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))

    signal = pd.Series(0, index=prices.index)
    signal[rsi < oversold] = 1    # market oversold → buy signal
    signal[rsi > overbought] = -1 # market overbought → sell signal

    return signal.shift(1).fillna(0)


# Carry Trade
def carry_trade(rate_foreign, rate_usd, threshold=0.5):
    """
    Generate trading signals based on an interest-rate Carry Trade strategy.

    Computes the carry (interest rate differential) between the foreign
    currency and USD.
    - carry >  threshold → foreign rate is higher → long foreign currency  (+1)
    - carry < -threshold → USD rate is higher     → short foreign currency (-1)
    - Otherwise          → differential too small → neutral                ( 0)

    The signal is shifted forward by one bar to avoid look-ahead bias.

    Parameters
    ----------
    rate_foreign : pd.Series
        Time series of the foreign currency's interest rate.
    rate_usd : pd.Series
        Time series of the USD interest rate.
    threshold : float, optional
        Minimum rate differential (in percentage points) required to open a
        position. Default is 0.5.

    Returns
    -------
    pd.Series
        Series of trading signals (+1, -1, or 0), shifted by one period.
    """
    carry = rate_foreign - rate_usd  # interest rate differential

    signal = pd.Series(0, index=carry.index)
    signal[carry > threshold] = 1    # foreign rate higher → long foreign currency
    signal[carry < -threshold] = -1  # USD rate higher → short foreign currency

    return signal.shift(1).fillna(0)


def sharpe_ratio(returns, rf=0.05):
    """
    Calculate the annualised Sharpe Ratio of a return series.

    Converts the annual risk-free rate to a daily equivalent (rf / 252),
    subtracts it from daily returns to get excess returns, then scales the
    result to an annual figure by multiplying by sqrt(252).

    A higher Sharpe Ratio indicates better risk-adjusted performance.
    Conventionally, a ratio >= 1 is considered acceptable.

    Parameters
    ----------
    returns : pd.Series
        Daily portfolio or strategy returns (as decimals, e.g. 0.01 = 1%).
    rf : float, optional
        Annual risk-free rate (as a decimal). Default is 0.05 (5%).

    Returns
    -------
    float
        Annualised Sharpe Ratio.
    """
    daily_rf = rf / 252
    excess   = returns - daily_rf
    return (excess.mean() / returns.std()) * np.sqrt(252)


def max_drawdown(returns):
    """
    Calculate the Maximum Drawdown (MDD) of a return series.

    Builds the cumulative equity curve from daily returns, tracks its running
    peak (highest point reached so far), and finds the largest percentage
    decline from a peak to a subsequent trough.

    Parameters
    ----------
    returns : pd.Series
        Daily portfolio or strategy returns (as decimals).

    Returns
    -------
    float
        Maximum drawdown expressed as a negative decimal
        (e.g. -0.25 means a 25% peak-to-trough loss).
        A value closer to 0 means less downside risk.
    """
    equity   = (1 + returns).cumprod()
    peak     = equity.cummax()
    drawdown = (equity - peak) / peak
    return drawdown.min()


def win_rate(returns):
    """
    Calculate the Win Rate of a trading strategy.

    Filters out flat (zero-return) periods so that only days with an active
    position are considered. Then computes the proportion of those active days
    that produced a positive return.

    Parameters
    ----------
    returns : pd.Series
        Daily portfolio or strategy returns (as decimals).

    Returns
    -------
    float
        Win rate as a decimal between 0 and 1
        (e.g. 0.55 means 55% of active trading days were profitable).
    """
    active = returns[returns != 0]
    return (active > 0).mean()


def profit_factor(returns):
    """
    Calculate the Profit Factor of a trading strategy.

    Profit Factor = total gross gains / total gross losses.
    - Value > 1  → strategy earns more than it loses (profitable overall)
    - Value < 1  → strategy loses more than it earns
    - Value = inf → no losing periods at all (theoretically perfect strategy)

    Parameters
    ----------
    returns : pd.Series
        Daily portfolio or strategy returns (as decimals).

    Returns
    -------
    float
        Profit Factor (gross gains divided by gross losses).
        Returns np.inf when there are zero losing periods.
    """
    gains  = returns[returns > 0].sum()
    losses = returns[returns < 0].abs().sum()
    return gains / losses if losses != 0 else np.inf