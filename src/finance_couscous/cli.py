"""Command-line interface for finance-couscous."""

import argparse
import sys

from rich.console import Console

from finance_couscous.data import fetch_security_data, get_security_info
from finance_couscous.display import display_multiple_statistics, display_statistics
from finance_couscous.statistics import calculate_statistics


def main() -> int:
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        prog="finance-couscous",
        description="Pull and display financial statistics for ASX securities",
    )

    parser.add_argument(
        "symbols",
        nargs="+",
        help="ASX stock symbol(s) (e.g., CBA BHP CSL)",
    )

    parser.add_argument(
        "-p",
        "--period",
        default="1y",
        choices=["1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "ytd", "max"],
        help="Period of historical data (default: 1y)",
    )

    parser.add_argument(
        "--compare",
        action="store_true",
        help="Show comparison table for multiple securities",
    )

    parser.add_argument(
        "--info",
        action="store_true",
        help="Show additional company information",
    )

    args = parser.parse_args()
    console = Console()

    try:
        stats_list = []

        for symbol in args.symbols:
            console.print(f"[dim]Fetching data for {symbol}...[/dim]")

            try:
                data = fetch_security_data(symbol, period=args.period)
                stats = calculate_statistics(data, symbol)
                stats_list.append(stats)

                if args.info:
                    info = get_security_info(symbol)
                    if info:
                        console.print(f"\n[bold cyan]Company Info: {symbol}[/bold cyan]")
                        name = info.get("longName", info.get("shortName", "N/A"))
                        console.print(f"  Name: {name}")
                        console.print(f"  Sector: {info.get('sector', 'N/A')}")
                        console.print(f"  Industry: {info.get('industry', 'N/A')}")

            except ValueError as e:
                console.print(f"[red]Error: {e}[/red]")
                continue

        if not stats_list:
            console.print("[red]No valid securities data retrieved.[/red]")
            return 1

        if args.compare and len(stats_list) > 1:
            display_multiple_statistics(stats_list, console)
        else:
            for stats in stats_list:
                display_statistics(stats, console)

        return 0

    except KeyboardInterrupt:
        console.print("\n[yellow]Operation cancelled.[/yellow]")
        return 130


if __name__ == "__main__":
    sys.exit(main())
