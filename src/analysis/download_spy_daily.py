#!/usr/bin/env python3
"""
Download SPY daily data from yfinance with proper MultiIndex handling.

Fixes the issue where yfinance returns MultiIndex columns that cause
column access failures.

Author: Trump Dollar Project
Created: 2026-02-02
"""

import yfinance as yf
import pandas as pd
from pathlib import Path

# Configuration
RAW_DIR = Path('/Users/jms2476/Dropbox/AI_coding/Trump/raw')

def download_spy_daily():
    """Download SPY daily data from yfinance, handling MultiIndex columns."""

    print("Downloading SPY daily data from yfinance...")

    # Download SPY data - use auto_adjust=False to get Adj Close if available
    spy = yf.download('SPY', start='2009-01-01', end='2026-02-01', progress=False, auto_adjust=False)

    # Debug: print column structure
    print(f"\nRaw columns: {spy.columns}")
    print(f"Column type: {type(spy.columns)}")

    # Handle MultiIndex columns from yfinance
    # yfinance returns MultiIndex with ('Close', 'SPY'), ('Open', 'SPY'), etc.
    if isinstance(spy.columns, pd.MultiIndex):
        print("\nDetected MultiIndex columns - flattening...")
        # Flatten by taking just the first level (the column names)
        spy.columns = spy.columns.get_level_values(0)

    print(f"Flattened columns: {spy.columns.tolist()}")

    # Reset index to make Date a column
    spy = spy.reset_index()

    # Rename columns for clarity (handle both old and new yfinance versions)
    rename_map = {
        'Date': 'date',
        'Open': 'open',
        'High': 'high',
        'Low': 'low',
        'Close': 'close',
        'Volume': 'volume'
    }

    # Check for Adj Close column (may be named differently in different yfinance versions)
    if 'Adj Close' in spy.columns:
        rename_map['Adj Close'] = 'adj_close'

    spy = spy.rename(columns=rename_map)

    # Compute daily returns - use adj_close if available, otherwise close
    if 'adj_close' in spy.columns:
        spy['return_pct'] = spy['adj_close'].pct_change() * 100
    else:
        print("Note: Using Close price for returns (Adj Close not available)")
        spy['return_pct'] = spy['close'].pct_change() * 100

    print(f"\nDownloaded {len(spy):,} rows")
    print(f"Date range: {spy['date'].min()} to {spy['date'].max()}")
    print(f"\nFirst 5 rows:")
    print(spy.head())

    # Save to CSV
    output_path = RAW_DIR / 'spy_daily.csv'
    spy.to_csv(output_path, index=False)
    print(f"\nSaved to {output_path}")

    return spy


if __name__ == '__main__':
    spy = download_spy_daily()

    # Summary statistics
    print("\n" + "=" * 50)
    print("SUMMARY STATISTICS")
    print("=" * 50)
    print(spy['return_pct'].describe())
