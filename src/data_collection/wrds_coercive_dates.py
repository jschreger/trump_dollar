#!/usr/bin/env python3
"""
Download WRDS TAQ SPY minute bars for coercive tweet dates only.

This script:
1. Loads classified Trump posts
2. Extracts dates with coercive tweets
3. Filters to trading days only (no weekends/holidays)
4. Queries WRDS TAQ for each date
5. Aggregates trades to minute OHLCV bars
6. Saves combined parquet file

Usage:
    /opt/anaconda3/bin/python3 wrds_coercive_dates.py

Credentials:
    Uses ~/.pgpass for WRDS authentication

Author: Trump Dollar Project
Created: 2026-02-01
"""

import logging
from datetime import datetime
from pathlib import Path
import pandas as pd
import numpy as np

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
DATA_DIR = Path('/Users/jms2476/Dropbox/AI_coding/Trump')
OUTPUT_DIR = DATA_DIR / 'raw'
TEMP_DIR = DATA_DIR / 'temp'
SYMBOL = 'SPY'

# US Market holidays (major ones for 2016-2026)
# Source: NYSE holiday schedule
US_HOLIDAYS = {
    # 2016
    '2016-11-24', '2016-12-26',
    # 2017
    '2017-01-02', '2017-01-16', '2017-02-20', '2017-04-14', '2017-05-29',
    '2017-07-04', '2017-09-04', '2017-11-23', '2017-12-25',
    # 2018
    '2018-01-01', '2018-01-15', '2018-02-19', '2018-03-30', '2018-05-28',
    '2018-07-04', '2018-09-03', '2018-11-22', '2018-12-05', '2018-12-25',
    # 2019
    '2019-01-01', '2019-01-21', '2019-02-18', '2019-04-19', '2019-05-27',
    '2019-07-04', '2019-09-02', '2019-11-28', '2019-12-25',
    # 2020
    '2020-01-01', '2020-01-20', '2020-02-17', '2020-04-10', '2020-05-25',
    '2020-07-03', '2020-09-07', '2020-11-26', '2020-12-25',
    # 2021
    '2021-01-01', '2021-01-18', '2021-02-15', '2021-04-02', '2021-05-31',
    '2021-07-05', '2021-09-06', '2021-11-25', '2021-12-24',
    # 2024
    '2024-01-01', '2024-01-15', '2024-02-19', '2024-03-29', '2024-05-27',
    '2024-06-19', '2024-07-04', '2024-09-02', '2024-11-28', '2024-12-25',
    # 2025
    '2025-01-01', '2025-01-20', '2025-02-17', '2025-04-18', '2025-05-26',
    '2025-06-19', '2025-07-04', '2025-09-01', '2025-11-27', '2025-12-25',
    # 2026
    '2026-01-01', '2026-01-19', '2026-02-16', '2026-04-03', '2026-05-25',
    '2026-06-19', '2026-07-03', '2026-09-07', '2026-11-26', '2026-12-25',
}


def get_coercive_trading_dates() -> list:
    """Load classified data and extract trading days with coercive tweets."""

    filepath = DATA_DIR / 'output' / 'trump_posts_presidential_classified.parquet'
    df = pd.read_parquet(filepath)

    logger.info(f"Loaded {len(df):,} posts")
    logger.info(f"Coercive posts: {df['is_coercive'].sum():,}")

    # Filter to coercive
    coercive = df[df['is_coercive'] == True].copy()

    # Extract dates
    coercive['date'] = pd.to_datetime(coercive['timestamp_utc']).dt.date
    unique_dates = sorted(coercive['date'].unique())
    logger.info(f"Unique dates with coercive posts: {len(unique_dates)}")

    # Filter to trading days (weekdays, not holidays)
    trading_dates = []
    for d in unique_dates:
        date_str = str(d)
        # Skip weekends
        if d.weekday() >= 5:
            continue
        # Skip holidays
        if date_str in US_HOLIDAYS:
            continue
        trading_dates.append(d)

    logger.info(f"Trading days with coercive posts: {len(trading_dates)}")

    # Save the dates for reference
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    dates_df = pd.DataFrame({'date': trading_dates})
    dates_df.to_csv(TEMP_DIR / 'coercive_trading_dates.csv', index=False)

    return trading_dates


def connect_wrds():
    """Connect to WRDS using credentials from ~/.pgpass."""
    import wrds

    pgpass_file = Path.home() / '.pgpass'
    username = None
    password = None

    if pgpass_file.exists():
        with open(pgpass_file, 'r') as f:
            for line in f:
                parts = line.strip().split(':')
                if len(parts) >= 5 and 'wrds' in parts[0]:
                    username = parts[3]
                    password = parts[4]
                    logger.info(f"Using credentials from ~/.pgpass for user '{username}'")
                    break

    if not username or not password:
        raise ValueError("No WRDS credentials found in ~/.pgpass")

    logger.info("Connecting to WRDS...")
    db = wrds.Connection(wrds_username=username, wrds_password=password)
    logger.info("Connected successfully")

    return db


def get_minute_bars_for_date(db, date, symbol: str = 'SPY') -> pd.DataFrame:
    """Query TAQ for a single date and return minute bars."""

    year = date.year
    date_str = date.strftime('%Y%m%d')

    # Query the per-day table
    query = f"""
    SELECT
        date,
        time_m as time,
        price,
        size as volume
    FROM taqm_{year}.ctm_{date_str}
    WHERE sym_root = '{symbol}'
      AND price > 0
      AND size > 0
      AND tr_corr = '00'
    ORDER BY time_m
    """

    try:
        df = db.raw_sql(query)

        if df.empty:
            logger.warning(f"  No data for {date}")
            return pd.DataFrame()

        # Create timestamp - handle both with and without microseconds
        df['timestamp'] = pd.to_datetime(
            df['date'].astype(str) + ' ' + df['time'].astype(str),
            format='mixed'
        )
        df['minute'] = df['timestamp'].dt.floor('min')

        # Aggregate to minute bars
        minute_bars = df.groupby('minute').agg({
            'price': ['first', 'max', 'min', 'last'],
            'volume': 'sum'
        }).reset_index()

        minute_bars.columns = ['timestamp', 'open', 'high', 'low', 'close', 'volume']
        minute_bars['date'] = date

        logger.info(f"  {date}: {len(df):,} trades -> {len(minute_bars):,} minute bars")

        return minute_bars

    except Exception as e:
        # Table might not exist for this date
        error_str = str(e)
        if 'does not exist' in error_str:
            logger.warning(f"  {date}: table not found (may be holiday or data gap)")
        else:
            logger.error(f"  {date}: query failed - {error_str[:100]}")

        try:
            db.connection.rollback()
        except:
            pass

        return pd.DataFrame()


def download_all_coercive_dates(db, dates: list) -> pd.DataFrame:
    """Download minute bars for all coercive trading dates."""

    all_bars = []
    total = len(dates)

    logger.info(f"\nDownloading SPY minute bars for {total} dates...")

    for i, date in enumerate(dates, 1):
        logger.info(f"[{i}/{total}] Processing {date}...")

        bars = get_minute_bars_for_date(db, date, SYMBOL)

        if not bars.empty:
            all_bars.append(bars)

        # Checkpoint every 50 dates
        if i % 50 == 0 and all_bars:
            checkpoint = pd.concat(all_bars, ignore_index=True)
            checkpoint_path = TEMP_DIR / 'spy_minute_checkpoint.parquet'
            checkpoint.to_parquet(checkpoint_path, index=False)
            logger.info(f"  Checkpoint saved: {len(checkpoint):,} bars")

    if all_bars:
        combined = pd.concat(all_bars, ignore_index=True)
        combined = combined.sort_values('timestamp').reset_index(drop=True)
        logger.info(f"\nTotal: {len(combined):,} minute bars from {len(all_bars)} dates")
        return combined
    else:
        logger.warning("No data retrieved")
        return pd.DataFrame()


def save_results(df: pd.DataFrame) -> str:
    """Save the minute bars to parquet."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    filepath = OUTPUT_DIR / 'spy_minute_coercive_days.parquet'

    df.to_parquet(filepath, index=False)
    file_size = filepath.stat().st_size

    logger.info(f"\nSaved {len(df):,} rows to {filepath}")
    logger.info(f"File size: {file_size/1024/1024:.2f} MB")

    return str(filepath)


def print_summary(df: pd.DataFrame):
    """Print summary statistics."""

    logger.info("\n" + "=" * 60)
    logger.info("DOWNLOAD SUMMARY")
    logger.info("=" * 60)

    unique_dates = df['date'].nunique()
    total_bars = len(df)

    logger.info(f"Trading days covered: {unique_dates}")
    logger.info(f"Total minute bars: {total_bars:,}")
    logger.info(f"Average bars per day: {total_bars/unique_dates:.0f}")

    # Date range
    min_date = df['timestamp'].min()
    max_date = df['timestamp'].max()
    logger.info(f"Date range: {min_date} to {max_date}")

    # Volume stats
    logger.info(f"\nVolume stats:")
    logger.info(f"  Total volume: {df['volume'].sum():,.0f}")
    logger.info(f"  Avg volume/minute: {df['volume'].mean():,.0f}")


def main():
    """Main entry point."""

    logger.info("=" * 60)
    logger.info("WRDS SPY MINUTE BARS - COERCIVE DATES ONLY")
    logger.info("=" * 60)

    # Get trading dates with coercive tweets
    trading_dates = get_coercive_trading_dates()

    if not trading_dates:
        logger.error("No trading dates found")
        return

    # Connect to WRDS
    db = connect_wrds()

    try:
        # Download minute bars
        df = download_all_coercive_dates(db, trading_dates)

        if not df.empty:
            # Save results
            save_results(df)
            print_summary(df)
    finally:
        db.close()
        logger.info("\nConnection closed")

    logger.info("\n" + "=" * 60)
    logger.info("DOWNLOAD COMPLETE")
    logger.info("=" * 60)


if __name__ == '__main__':
    main()
