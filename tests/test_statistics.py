"""Tests for the statistics module."""

import numpy as np
import pandas as pd
import pytest

from finance_couscous.statistics import (
    SecurityStatistics,
    calculate_returns,
    calculate_rsi,
    calculate_sharpe_ratio,
    calculate_sma,
    calculate_statistics,
    calculate_volatility,
)


@pytest.fixture
def sample_price_data() -> pd.DataFrame:
    """Create sample price data for testing."""
    dates = pd.date_range(start="2023-01-01", periods=100, freq="B")
    np.random.seed(42)

    # Generate synthetic price data
    prices = 100 * np.cumprod(1 + np.random.randn(100) * 0.02)

    data = pd.DataFrame(
        {
            "Open": prices * 0.99,
            "High": prices * 1.02,
            "Low": prices * 0.98,
            "Close": prices,
            "Adj Close": prices,
            "Volume": np.random.randint(1000000, 10000000, 100),
        },
        index=dates,
    )
    return data


@pytest.fixture
def sample_prices() -> pd.Series:
    """Create sample price series for testing."""
    return pd.Series([100, 102, 101, 105, 103, 108, 107, 110, 112, 115])


class TestCalculateReturns:
    """Tests for calculate_returns function."""

    def test_returns_length(self, sample_prices: pd.Series) -> None:
        """Returns should have one less element than prices."""
        returns = calculate_returns(sample_prices)
        assert len(returns) == len(sample_prices) - 1

    def test_returns_values(self) -> None:
        """Test specific return calculations."""
        prices = pd.Series([100, 110, 99])
        returns = calculate_returns(prices)
        expected = pd.Series([0.10, -0.10], index=[1, 2])
        pd.testing.assert_series_equal(returns, expected, atol=0.001)

    def test_empty_prices(self) -> None:
        """Empty prices should return empty returns."""
        prices = pd.Series([], dtype=float)
        returns = calculate_returns(prices)
        assert len(returns) == 0


class TestCalculateVolatility:
    """Tests for calculate_volatility function."""

    def test_volatility_positive(self, sample_prices: pd.Series) -> None:
        """Volatility should be positive."""
        returns = calculate_returns(sample_prices)
        vol = calculate_volatility(returns)
        assert vol > 0

    def test_annualized_higher(self, sample_prices: pd.Series) -> None:
        """Annualized volatility should be higher than daily."""
        returns = calculate_returns(sample_prices)
        daily_vol = calculate_volatility(returns, annualize=False)
        annual_vol = calculate_volatility(returns, annualize=True)
        assert annual_vol > daily_vol

    def test_zero_returns(self) -> None:
        """Zero returns should have zero volatility."""
        returns = pd.Series([0.0, 0.0, 0.0, 0.0])
        vol = calculate_volatility(returns)
        assert vol == 0.0


class TestCalculateSMA:
    """Tests for calculate_sma function."""

    def test_sma_calculation(self) -> None:
        """Test SMA calculation."""
        prices = pd.Series([10, 20, 30, 40, 50])
        sma = calculate_sma(prices, window=3)
        assert sma == pytest.approx(40.0)  # (30 + 40 + 50) / 3

    def test_insufficient_data(self) -> None:
        """SMA should return None if not enough data."""
        prices = pd.Series([10, 20])
        sma = calculate_sma(prices, window=5)
        assert sma is None

    def test_exact_window_size(self) -> None:
        """SMA with exact window size should work."""
        prices = pd.Series([10, 20, 30])
        sma = calculate_sma(prices, window=3)
        assert sma == pytest.approx(20.0)


class TestCalculateRSI:
    """Tests for calculate_rsi function."""

    def test_rsi_range(self, sample_prices: pd.Series) -> None:
        """RSI should be between 0 and 100."""
        # Extend sample to have enough data points
        extended = pd.concat([sample_prices] * 3, ignore_index=True)
        rsi = calculate_rsi(extended)
        assert rsi is not None
        assert 0 <= rsi <= 100

    def test_insufficient_data(self) -> None:
        """RSI should return None if not enough data."""
        prices = pd.Series([100, 102, 101])
        rsi = calculate_rsi(prices)
        assert rsi is None


class TestCalculateSharpeRatio:
    """Tests for calculate_sharpe_ratio function."""

    def test_sharpe_with_positive_returns(self) -> None:
        """Sharpe ratio with consistent positive returns should be positive."""
        returns = pd.Series([0.01] * 252)  # 1% daily for a year
        sharpe = calculate_sharpe_ratio(returns)
        assert sharpe is not None
        assert sharpe > 0

    def test_sharpe_with_negative_returns(self) -> None:
        """Sharpe ratio with negative returns should be negative."""
        returns = pd.Series([-0.01] * 252)
        sharpe = calculate_sharpe_ratio(returns)
        assert sharpe is not None
        assert sharpe < 0

    def test_insufficient_data(self) -> None:
        """Sharpe ratio should return None with insufficient data."""
        returns = pd.Series([0.01])
        sharpe = calculate_sharpe_ratio(returns)
        assert sharpe is None


class TestCalculateStatistics:
    """Tests for calculate_statistics function."""

    def test_returns_statistics_object(
        self, sample_price_data: pd.DataFrame
    ) -> None:
        """Should return a SecurityStatistics object."""
        stats = calculate_statistics(sample_price_data, "TEST")
        assert isinstance(stats, SecurityStatistics)

    def test_symbol_uppercase(self, sample_price_data: pd.DataFrame) -> None:
        """Symbol should be uppercase."""
        stats = calculate_statistics(sample_price_data, "test")
        assert stats.symbol == "TEST"

    def test_period_dates_set(self, sample_price_data: pd.DataFrame) -> None:
        """Period dates should be set correctly."""
        stats = calculate_statistics(sample_price_data, "TEST")
        assert stats.period_start == "2023-01-02"
        assert stats.trading_days == 100

    def test_price_metrics(self, sample_price_data: pd.DataFrame) -> None:
        """Price metrics should be calculated."""
        stats = calculate_statistics(sample_price_data, "TEST")
        assert stats.current_price > 0
        assert stats.period_high >= stats.current_price
        assert stats.period_low <= stats.current_price
        assert stats.period_low <= stats.period_high

    def test_volume_metrics(self, sample_price_data: pd.DataFrame) -> None:
        """Volume metrics should be calculated."""
        stats = calculate_statistics(sample_price_data, "TEST")
        assert stats.average_volume > 0
        assert stats.total_volume > 0
