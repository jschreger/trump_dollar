#!/usr/bin/env python3
"""
FRED Data Collection Script for Treasury Yields and FX Data

This script downloads economic data from FRED (Federal Reserve Economic Data)
for analyzing market responses to Trump tweets.

Data Series Collected:
-----------------------
Treasury Yields:
    - DGS2:  2-Year Treasury Constant Maturity Rate
    - DGS5:  5-Year Treasury Constant Maturity Rate
    - DGS10: 10-Year Treasury Constant Maturity Rate
    - DGS30: 30-Year Treasury Constant Maturity Rate

Dollar/FX Data:
    - DTWEXBGS: Broad Trade Weighted US Dollar Index (Goods and Services)
    - DEXUSEU:  US Dollar / Euro Exchange Rate
    - DEXJPUS:  Japanese Yen / US Dollar Exchange Rate
    - DEXUSUK:  US Dollar / UK Pound Exchange Rate

Date Range: 2009-01-01 to present (covers all Trump tweet periods)

Usage:
    python fred_data.py

Output:
    - raw/fred_treasury.csv: Treasury yield data
    - raw/fred_fx.csv: Dollar index and FX data

Author: Trump Dollar Project
Created: 2026-02-01
"""

import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
from io import StringIO
import warnings
import requests

# Suppress deprecation warnings
warnings.filterwarnings('ignore', category=FutureWarning)


# Configuration
START_DATE = '2009-01-01'
END_DATE = datetime.now().strftime('%Y-%m-%d')

# Output directory
OUTPUT_DIR = Path('/Users/jms2476/Dropbox/AI_coding/Trump/raw')

# FRED Series Definitions
TREASURY_SERIES = {
    'DGS2': '2-Year Treasury Constant Maturity Rate',
    'DGS5': '5-Year Treasury Constant Maturity Rate',
    'DGS10': '10-Year Treasury Constant Maturity Rate',
    'DGS30': '30-Year Treasury Constant Maturity Rate',
}

FX_SERIES = {
    'DTWEXBGS': 'Broad Trade Weighted US Dollar Index (Goods and Services)',
    'DEXUSEU': 'US Dollar / Euro Exchange Rate',
    'DEXJPUS': 'Japanese Yen / US Dollar Exchange Rate',
    'DEXUSUK': 'US Dollar / UK Pound Exchange Rate',
}


def fetch_fred_data(series_list: list, start_date: str, end_date: str) -> pd.DataFrame:
    """
    Fetch data from FRED using the requests library.

    This function uses direct HTTP requests to FRED's CSV download endpoint,
    which is more reliable than pandas_datareader (which has Python 3.12
    compatibility issues with distutils).

    Parameters:
    -----------
    series_list : list
        List of FRED series IDs to fetch
    start_date : str
        Start date in 'YYYY-MM-DD' format
    end_date : str
        End date in 'YYYY-MM-DD' format

    Returns:
    --------
    pd.DataFrame
        DataFrame with date index and series columns
    """
    # Use direct fetch with requests library (more reliable than pandas_datareader)
    return fetch_fred_direct(series_list, start_date, end_date)


def fetch_fred_direct(series_list: list, start_date: str, end_date: str) -> pd.DataFrame:
    """
    Fetch data directly from FRED download URLs using requests library.

    Parameters:
    -----------
    series_list : list
        List of FRED series IDs to fetch
    start_date : str
        Start date in 'YYYY-MM-DD' format
    end_date : str
        End date in 'YYYY-MM-DD' format

    Returns:
    --------
    pd.DataFrame
        DataFrame with date index and series columns
    """
    all_series = []

    for series_id in series_list:
        print(f"  Fetching {series_id}...")

        # FRED provides CSV downloads without API key
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"

        try:
            # Use requests to handle SSL properly
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            # Parse CSV from response text
            df = pd.read_csv(
                StringIO(response.text),
                parse_dates=['observation_date'],
                index_col='observation_date',
                na_values=['.', 'NA', '']
            )
            df.index.name = 'DATE'
            df.columns = [series_id]
            all_series.append(df)
            print(f"    Success: {len(df)} observations")
        except Exception as e:
            print(f"    Error fetching {series_id}: {e}")
            continue

    if not all_series:
        raise ValueError("No series could be fetched")

    # Combine all series
    combined = pd.concat(all_series, axis=1)

    # Filter to date range
    combined = combined.loc[start_date:end_date]

    return combined


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean FRED data - handle missing values and data quality issues.

    Parameters:
    -----------
    df : pd.DataFrame
        Raw FRED data

    Returns:
    --------
    pd.DataFrame
        Cleaned data
    """
    # Replace '.' with NaN (FRED uses '.' for missing)
    df = df.replace('.', np.nan)

    # Convert to numeric
    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    # Sort by date
    df = df.sort_index()

    return df


def report_stats(df: pd.DataFrame, series_descriptions: dict) -> dict:
    """
    Generate statistics report for the data.

    Parameters:
    -----------
    df : pd.DataFrame
        Data to analyze
    series_descriptions : dict
        Dictionary mapping series IDs to descriptions

    Returns:
    --------
    dict
        Statistics dictionary
    """
    stats = {}

    print("\n" + "=" * 70)
    print("DATA STATISTICS REPORT")
    print("=" * 70)

    for col in df.columns:
        desc = series_descriptions.get(col, col)
        non_null = df[col].notna().sum()
        total = len(df)
        pct_missing = (total - non_null) / total * 100

        print(f"\n{col}: {desc}")
        print(f"  Observations: {non_null:,} / {total:,} ({pct_missing:.1f}% missing)")
        print(f"  Date range: {df[col].first_valid_index()} to {df[col].last_valid_index()}")

        if non_null > 0:
            print(f"  Min: {df[col].min():.4f}")
            print(f"  Max: {df[col].max():.4f}")
            print(f"  Mean: {df[col].mean():.4f}")
            print(f"  Std: {df[col].std():.4f}")

        stats[col] = {
            'description': desc,
            'observations': non_null,
            'total_rows': total,
            'pct_missing': pct_missing,
            'first_date': str(df[col].first_valid_index()),
            'last_date': str(df[col].last_valid_index()),
            'min': df[col].min() if non_null > 0 else None,
            'max': df[col].max() if non_null > 0 else None,
            'mean': df[col].mean() if non_null > 0 else None,
            'std': df[col].std() if non_null > 0 else None,
        }

    return stats


def save_data(df: pd.DataFrame, filename: str, output_dir: Path) -> str:
    """
    Save DataFrame to CSV.

    Parameters:
    -----------
    df : pd.DataFrame
        Data to save
    filename : str
        Output filename
    output_dir : Path
        Output directory

    Returns:
    --------
    str
        Full path to saved file
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    filepath = output_dir / filename

    # Reset index to get date as a column
    df_out = df.reset_index()
    df_out.rename(columns={'index': 'date', 'DATE': 'date'}, inplace=True)

    # Ensure date column name is lowercase 'date'
    if 'DATE' in df_out.columns:
        df_out.rename(columns={'DATE': 'date'}, inplace=True)

    df_out.to_csv(filepath, index=False)
    print(f"\nSaved: {filepath}")

    return str(filepath)


def main():
    """Main function to collect all FRED data."""
    print("=" * 70)
    print("FRED DATA COLLECTION")
    print(f"Date Range: {START_DATE} to {END_DATE}")
    print("=" * 70)

    # Collect Treasury Data
    print("\n--- Treasury Yields ---")
    treasury_series = list(TREASURY_SERIES.keys())
    treasury_df = fetch_fred_data(treasury_series, START_DATE, END_DATE)
    treasury_df = clean_data(treasury_df)

    treasury_stats = report_stats(treasury_df, TREASURY_SERIES)
    save_data(treasury_df, 'fred_treasury.csv', OUTPUT_DIR)

    # Collect FX Data
    print("\n\n--- Dollar Index and FX Rates ---")
    fx_series = list(FX_SERIES.keys())
    fx_df = fetch_fred_data(fx_series, START_DATE, END_DATE)
    fx_df = clean_data(fx_df)

    fx_stats = report_stats(fx_df, FX_SERIES)
    save_data(fx_df, 'fred_fx.csv', OUTPUT_DIR)

    # Summary
    print("\n" + "=" * 70)
    print("DATA COLLECTION COMPLETE")
    print("=" * 70)

    print("\nFiles created:")
    print(f"  - {OUTPUT_DIR / 'fred_treasury.csv'}")
    print(f"  - {OUTPUT_DIR / 'fred_fx.csv'}")

    print("\nData Quality Notes:")
    print("  - FRED data is daily but excludes weekends and holidays")
    print("  - Missing values (marked as '.') converted to NaN")
    print("  - Some series may have different start dates")
    print("  - Treasury yields are constant maturity rates (not actual bond prices)")
    print("  - DTWEXBGS is indexed to Jan 2006=100")

    return treasury_stats, fx_stats


if __name__ == '__main__':
    main()
