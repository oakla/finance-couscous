"""Data fetching module for ASX securities."""

from datetime import datetime
from typing import Literal

import pandas as pd
import yfinance as yf


def get_asx_ticker(symbol: str) -> str:
    """Convert a symbol to ASX ticker format by appending .AX if needed.

    Args:
        symbol: The stock symbol (e.g., 'CBA' or 'CBA.AX')

    Returns:
        The symbol with .AX suffix for ASX trading
    """
    symbol = symbol.upper().strip()
    if not symbol.endswith(".AX"):
        return f"{symbol}.AX"
    return symbol


def fetch_security_data(
    symbol: str,
    period: Literal[
        "1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "ytd", "max"
    ] = "1y",
    start: str | datetime | None = None,
    end: str | datetime | None = None,
) -> pd.DataFrame:
    """Fetch historical price data for an ASX security.

    Args:
        symbol: The ASX stock symbol (e.g., 'CBA' for Commonwealth Bank)
        period: The period of data to fetch (default: '1y')
                Valid periods: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
        start: Start date for data (overrides period if set with end)
        end: End date for data (overrides period if set with start)

    Returns:
        DataFrame with columns: Open, High, Low, Close, Adj Close, Volume

    Raises:
        ValueError: If no data is available for the symbol
    """
    ticker = get_asx_ticker(symbol)
    stock = yf.Ticker(ticker)

    if start and end:
        data = stock.history(start=start, end=end)
    else:
        data = stock.history(period=period)

    if data.empty:
        raise ValueError(
            f"No data available for symbol '{symbol}'. "
            f"Ensure '{ticker}' is a valid ASX ticker."
        )

    return data


def get_security_info(symbol: str) -> dict:
    """Get information about an ASX security.

    Args:
        symbol: The ASX stock symbol

    Returns:
        Dictionary with security information (name, sector, etc.),
        or empty dict if the info cannot be retrieved.
    """
    ticker = get_asx_ticker(symbol)
    try:
        stock = yf.Ticker(ticker)
        return stock.info
    except Exception:
        return {}
