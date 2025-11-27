"""Tests for the display module."""

import io

from rich.console import Console

from finance_couscous.display import (
    display_statistics,
    format_currency,
    format_number,
    format_percentage,
)
from finance_couscous.statistics import SecurityStatistics


class TestFormatNumber:
    """Tests for format_number function."""

    def test_formats_integers(self) -> None:
        """Should format integers with commas."""
        assert format_number(1000000, 0) == "1,000,000"

    def test_formats_floats(self) -> None:
        """Should format floats with specified decimals."""
        assert format_number(1234.5678, 2) == "1,234.57"

    def test_handles_none(self) -> None:
        """Should return N/A for None values."""
        assert format_number(None) == "N/A"


class TestFormatPercentage:
    """Tests for format_percentage function."""

    def test_positive_percentage(self) -> None:
        """Positive percentages should include + and be green."""
        result = format_percentage(10.5)
        assert "+10.50%" in result
        assert "green" in result

    def test_negative_percentage(self) -> None:
        """Negative percentages should be red."""
        result = format_percentage(-5.25)
        assert "-5.25%" in result
        assert "red" in result

    def test_zero_percentage(self) -> None:
        """Zero should not have color."""
        result = format_percentage(0.0)
        assert "+0.00%" in result
        assert "green" not in result
        assert "red" not in result

    def test_handles_none(self) -> None:
        """Should return N/A for None values."""
        assert format_percentage(None) == "N/A"


class TestFormatCurrency:
    """Tests for format_currency function."""

    def test_default_symbol(self) -> None:
        """Should use $ as default currency symbol."""
        assert format_currency(100.50) == "$100.50"

    def test_custom_symbol(self) -> None:
        """Should allow custom currency symbol."""
        assert format_currency(100.50, "AU$") == "AU$100.50"

    def test_handles_none(self) -> None:
        """Should return N/A for None values."""
        assert format_currency(None) == "N/A"

    def test_formats_large_numbers(self) -> None:
        """Should format large numbers with commas."""
        assert format_currency(1234567.89) == "$1,234,567.89"


class TestDisplayStatistics:
    """Tests for display_statistics function."""

    def test_displays_without_error(self) -> None:
        """Should display statistics without raising errors."""
        stats = SecurityStatistics(
            symbol="TEST",
            period_start="2023-01-01",
            period_end="2023-12-31",
            current_price=100.50,
            period_high=120.00,
            period_low=80.00,
            period_return_pct=10.5,
            annualized_return_pct=12.3,
            volatility_pct=25.0,
            average_volume=1000000,
            total_volume=250000000,
            trading_days=250,
            sma_20=98.50,
            sma_50=95.00,
            sma_200=90.00,
            rsi=55.0,
            sharpe_ratio=0.75,
        )

        output = io.StringIO()
        console = Console(file=output, force_terminal=True, width=100)
        display_statistics(stats, console)

        output_str = output.getvalue()
        assert "TEST" in output_str
        assert "100.50" in output_str

    def test_handles_none_values(self) -> None:
        """Should handle None values gracefully."""
        stats = SecurityStatistics(
            symbol="TEST",
            period_start="2023-01-01",
            period_end="2023-12-31",
            current_price=100.50,
            period_high=120.00,
            period_low=80.00,
            period_return_pct=10.5,
            annualized_return_pct=12.3,
            volatility_pct=25.0,
            average_volume=1000000,
            total_volume=250000000,
            trading_days=50,
            sma_20=None,
            sma_50=None,
            sma_200=None,
            rsi=None,
            sharpe_ratio=None,
        )

        output = io.StringIO()
        console = Console(file=output, force_terminal=True, width=100)
        display_statistics(stats, console)

        output_str = output.getvalue()
        assert "N/A" in output_str
