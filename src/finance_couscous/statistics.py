"""Statistics calculation module for financial data."""

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class SecurityStatistics:
    """Container for calculated security statistics."""

    symbol: str
    period_start: str
    period_end: str
    current_price: float
    period_high: float
    period_low: float
    period_return_pct: float
    annualized_return_pct: float
    volatility_pct: float
    average_volume: float
    total_volume: int
    trading_days: int
    sma_20: float | None
    sma_50: float | None
    sma_200: float | None
    rsi: float | None
    sharpe_ratio: float | None


def calculate_returns(prices: pd.Series) -> pd.Series:
    """Calculate daily percentage returns.

    Args:
        prices: Series of prices (typically Close or Adj Close)

    Returns:
        Series of daily percentage returns
    """
    return prices.pct_change().dropna()


def calculate_volatility(returns: pd.Series, annualize: bool = True) -> float:
    """Calculate volatility (standard deviation of returns).

    Args:
        returns: Series of returns
        annualize: If True, annualize the volatility (assume 252 trading days)

    Returns:
        Volatility as a decimal (multiply by 100 for percentage)
    """
    vol = returns.std()
    if annualize:
        vol *= np.sqrt(252)
    return float(vol)


def calculate_sma(prices: pd.Series, window: int) -> float | None:
    """Calculate Simple Moving Average.

    Args:
        prices: Series of prices
        window: Number of periods for the moving average

    Returns:
        The current SMA value, or None if not enough data
    """
    if len(prices) < window:
        return None
    return float(prices.rolling(window=window).mean().iloc[-1])


def calculate_rsi(prices: pd.Series, periods: int = 14) -> float | None:
    """Calculate Relative Strength Index (RSI).

    Args:
        prices: Series of prices
        periods: Number of periods for RSI calculation (default: 14)

    Returns:
        RSI value (0-100), or None if not enough data
    """
    if len(prices) < periods + 1:
        return None

    delta = prices.diff().dropna()
    gains = delta.where(delta > 0, 0.0)
    losses = -delta.where(delta < 0, 0.0)

    avg_gain = gains.rolling(window=periods, min_periods=periods).mean()
    avg_loss = losses.rolling(window=periods, min_periods=periods).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))

    return float(rsi.iloc[-1]) if not pd.isna(rsi.iloc[-1]) else None


def calculate_sharpe_ratio(
    returns: pd.Series, risk_free_rate: float = 0.04
) -> float | None:
    """Calculate the Sharpe Ratio.

    Args:
        returns: Series of daily returns
        risk_free_rate: Annual risk-free rate (default: 4%)

    Returns:
        Annualized Sharpe Ratio, or None if volatility is zero
    """
    if len(returns) < 2:
        return None

    daily_rf = risk_free_rate / 252
    excess_returns = returns - daily_rf
    mean_excess = excess_returns.mean()
    std_excess = excess_returns.std()

    if std_excess == 0:
        return None

    # Annualize the Sharpe ratio
    sharpe = (mean_excess / std_excess) * np.sqrt(252)
    return float(sharpe)


def calculate_statistics(data: pd.DataFrame, symbol: str) -> SecurityStatistics:
    """Calculate comprehensive statistics for a security.

    Args:
        data: DataFrame with price data (from fetch_security_data)
        symbol: The security symbol for labeling

    Returns:
        SecurityStatistics object with all calculated metrics
    """
    close_prices = data["Close"]
    returns = calculate_returns(close_prices)

    # Period metrics
    period_start = data.index[0].strftime("%Y-%m-%d")
    period_end = data.index[-1].strftime("%Y-%m-%d")
    current_price = float(close_prices.iloc[-1])
    period_high = float(close_prices.max())
    period_low = float(close_prices.min())

    # Return calculations
    start_price = float(close_prices.iloc[0])
    if start_price == 0:
        period_return = 0.0
    else:
        period_return = (current_price - start_price) / start_price
    trading_days = len(data)
    years = trading_days / 252
    annualized_return = ((1 + period_return) ** (1 / years) - 1) if years > 0 else 0

    # Volatility
    volatility = calculate_volatility(returns)

    # Volume
    average_volume = float(data["Volume"].mean())
    total_volume = int(data["Volume"].sum())

    # Moving averages
    sma_20 = calculate_sma(close_prices, 20)
    sma_50 = calculate_sma(close_prices, 50)
    sma_200 = calculate_sma(close_prices, 200)

    # Technical indicators
    rsi = calculate_rsi(close_prices)
    sharpe = calculate_sharpe_ratio(returns)

    return SecurityStatistics(
        symbol=symbol.upper(),
        period_start=period_start,
        period_end=period_end,
        current_price=current_price,
        period_high=period_high,
        period_low=period_low,
        period_return_pct=period_return * 100,
        annualized_return_pct=annualized_return * 100,
        volatility_pct=volatility * 100,
        average_volume=average_volume,
        total_volume=total_volume,
        trading_days=trading_days,
        sma_20=sma_20,
        sma_50=sma_50,
        sma_200=sma_200,
        rsi=rsi,
        sharpe_ratio=sharpe,
    )
