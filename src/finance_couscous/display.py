"""Display module for formatted output of financial statistics."""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from finance_couscous.statistics import SecurityStatistics


def format_number(value: float | int | None, decimals: int = 2) -> str:
    """Format a number for display.

    Args:
        value: The number to format
        decimals: Number of decimal places

    Returns:
        Formatted string or 'N/A' if value is None
    """
    if value is None:
        return "N/A"
    if isinstance(value, int):
        return f"{value:,}"
    return f"{value:,.{decimals}f}"


def format_percentage(value: float | None, decimals: int = 2) -> str:
    """Format a percentage value with color indication.

    Args:
        value: The percentage value
        decimals: Number of decimal places

    Returns:
        Formatted percentage string with color tags
    """
    if value is None:
        return "N/A"
    formatted = f"{value:+.{decimals}f}%"
    if value > 0:
        return f"[green]{formatted}[/green]"
    elif value < 0:
        return f"[red]{formatted}[/red]"
    return formatted


def format_currency(value: float | None, symbol: str = "$") -> str:
    """Format a currency value.

    Args:
        value: The currency value
        symbol: Currency symbol (default: $)

    Returns:
        Formatted currency string
    """
    if value is None:
        return "N/A"
    return f"{symbol}{value:,.2f}"


def display_statistics(
    stats: SecurityStatistics, console: Console | None = None
) -> None:
    """Display security statistics in a formatted table.

    Args:
        stats: SecurityStatistics object to display
        console: Optional Rich Console instance
    """
    if console is None:
        console = Console()

    # Create the main table
    # Symbol may or may not already have .AX suffix, ensure no double suffix
    display_symbol = (
        stats.symbol if stats.symbol.endswith(".AX") else f"{stats.symbol}.AX"
    )
    table = Table(
        title=f"📈 {display_symbol} Financial Statistics",
        show_header=True,
        header_style="bold cyan",
    )

    table.add_column("Metric", style="bold")
    table.add_column("Value", justify="right")

    # Period Information
    table.add_row("Period", f"{stats.period_start} to {stats.period_end}")
    table.add_row("Trading Days", format_number(stats.trading_days, 0))
    table.add_row("", "")  # Separator

    # Price Information
    table.add_row("[bold yellow]Price Information[/bold yellow]", "")
    table.add_row("Current Price", format_currency(stats.current_price))
    table.add_row("Period High", format_currency(stats.period_high))
    table.add_row("Period Low", format_currency(stats.period_low))
    table.add_row("", "")

    # Returns
    table.add_row("[bold yellow]Returns[/bold yellow]", "")
    table.add_row("Period Return", format_percentage(stats.period_return_pct))
    table.add_row("Annualized Return", format_percentage(stats.annualized_return_pct))
    table.add_row("", "")

    # Risk Metrics
    table.add_row("[bold yellow]Risk Metrics[/bold yellow]", "")
    table.add_row("Volatility (Annualized)", f"{stats.volatility_pct:.2f}%")
    table.add_row("Sharpe Ratio", format_number(stats.sharpe_ratio))
    table.add_row("", "")

    # Moving Averages
    table.add_row("[bold yellow]Moving Averages[/bold yellow]", "")
    table.add_row("SMA (20-day)", format_currency(stats.sma_20))
    table.add_row("SMA (50-day)", format_currency(stats.sma_50))
    table.add_row("SMA (200-day)", format_currency(stats.sma_200))
    table.add_row("", "")

    # Technical Indicators
    table.add_row("[bold yellow]Technical Indicators[/bold yellow]", "")
    rsi_value = format_number(stats.rsi)
    if stats.rsi is not None:
        if stats.rsi >= 70:
            rsi_value = f"[red]{rsi_value} (Overbought)[/red]"
        elif stats.rsi <= 30:
            rsi_value = f"[green]{rsi_value} (Oversold)[/green]"
    table.add_row("RSI (14-day)", rsi_value)
    table.add_row("", "")

    # Volume
    table.add_row("[bold yellow]Volume[/bold yellow]", "")
    table.add_row("Average Daily Volume", format_number(stats.average_volume, 0))
    table.add_row("Total Volume", format_number(stats.total_volume, 0))

    console.print()
    console.print(
        Panel(
            table,
            border_style="blue",
            padding=(1, 2),
        )
    )
    console.print()


def display_multiple_statistics(
    stats_list: list[SecurityStatistics], console: Console | None = None
) -> None:
    """Display statistics for multiple securities in a comparison table.

    Args:
        stats_list: List of SecurityStatistics objects
        console: Optional Rich Console instance
    """
    if console is None:
        console = Console()

    if not stats_list:
        console.print("[yellow]No statistics to display[/yellow]")
        return

    table = Table(
        title="📊 ASX Securities Comparison",
        show_header=True,
        header_style="bold cyan",
    )

    table.add_column("Symbol", style="bold")
    table.add_column("Price", justify="right")
    table.add_column("Period Return", justify="right")
    table.add_column("Ann. Return", justify="right")
    table.add_column("Volatility", justify="right")
    table.add_column("Sharpe", justify="right")
    table.add_column("RSI", justify="right")

    for stats in stats_list:
        table.add_row(
            stats.symbol,
            format_currency(stats.current_price),
            format_percentage(stats.period_return_pct),
            format_percentage(stats.annualized_return_pct),
            f"{stats.volatility_pct:.1f}%",
            format_number(stats.sharpe_ratio),
            format_number(stats.rsi, 1),
        )

    console.print()
    console.print(Panel(table, border_style="blue", padding=(1, 2)))
    console.print()
