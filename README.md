# finance-couscous

Pull and display financial data and statistics for ASX (Australian Securities Exchange) securities.

## Features

- Fetch historical price data for any ASX-listed security
- Calculate comprehensive financial statistics including:
  - Price metrics (current, high, low)
  - Returns (period and annualized)
  - Risk metrics (volatility, Sharpe ratio)
  - Technical indicators (SMA, RSI)
  - Volume statistics
- Display statistics in beautifully formatted tables
- Compare multiple securities side-by-side

## Installation

```bash
pip install -e .
```

For development:

```bash
pip install -e ".[dev]"
```

## Usage

### Command Line

Analyze a single ASX security:

```bash
finance-couscous CBA
```

Compare multiple securities:

```bash
finance-couscous CBA BHP CSL --compare
```

Specify a different time period:

```bash
finance-couscous CBA --period 2y
```

Show company information:

```bash
finance-couscous CBA --info
```

### Python API

```python
from finance_couscous import fetch_security_data, calculate_statistics, display_statistics

# Fetch data for Commonwealth Bank
data = fetch_security_data("CBA", period="1y")

# Calculate statistics
stats = calculate_statistics(data, "CBA")

# Display nicely formatted output
display_statistics(stats)
```

## Available Periods

- `1d` - 1 day
- `5d` - 5 days
- `1mo` - 1 month
- `3mo` - 3 months
- `6mo` - 6 months
- `1y` - 1 year (default)
- `2y` - 2 years
- `5y` - 5 years
- `10y` - 10 years
- `ytd` - Year to date
- `max` - Maximum available data

## Calculated Statistics

| Category | Metric | Description |
|----------|--------|-------------|
| **Price** | Current Price | Latest closing price |
| | Period High/Low | Highest and lowest prices in period |
| **Returns** | Period Return | Total return over the period |
| | Annualized Return | Return adjusted to annual rate |
| **Risk** | Volatility | Annualized standard deviation of returns |
| | Sharpe Ratio | Risk-adjusted return measure |
| **Technical** | SMA (20/50/200) | Simple Moving Averages |
| | RSI | Relative Strength Index (14-day) |
| **Volume** | Average/Total | Volume statistics |

## Development

Run tests:

```bash
pytest
```

Run tests with coverage:

```bash
pytest --cov=finance_couscous
```
