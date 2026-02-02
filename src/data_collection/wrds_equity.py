#!/usr/bin/env python3
"""
WRDS Equity Data Collection Script

Downloads SPY (S&P 500 ETF) minute-level data from WRDS TAQ database.

Data Source: NYSE TAQ (Trade and Quote) via WRDS
Coverage: 2017-2021 (first term), 2025-present (second term)

Authentication:
    - Requires WRDS username/password
    - Will prompt on first run, then saves to ~/.pgpass

Usage:
    python wrds_equity.py                    # Download all periods
    python wrds_equity.py --year 2020        # Download specific year
    python wrds_equity.py --test             # Test connection only

Output:
    - raw/spy_minute_YYYY.parquet (one file per year)
    - raw/spy_minute.parquet (combined file)

Author: Trump Dollar Project
Created: 2026-02-01
"""

import argparse
import logging
from datetime import datetime, timedelta
from pathlib import Path
import sys

import pandas as pd
import numpy as np

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
OUTPUT_DIR = Path('/Users/jms2476/Dropbox/AI_coding/Trump/raw')
SYMBOL = 'SPY'

# Date ranges for Trump tweet periods
DATE_RANGES = {
    'first_term': [
        ('2017-01-01', '2017-12-31'),
        ('2018-01-01', '2018-12-31'),
        ('2019-01-01', '2019-12-31'),
        ('2020-01-01', '2020-12-31'),
        ('2021-01-01', '2021-01-08'),  # Until Twitter suspension
    ],
    'second_term': [
        ('2025-01-01', '2025-12-31'),
        ('2026-01-01', datetime.now().strftime('%Y-%m-%d')),
    ]
}


def connect_wrds(username: str = None, password: str = None):
    """
    Connect to WRDS database.

    Args:
        username: WRDS username (or set WRDS_USERNAME env var)
        password: WRDS password (or set WRDS_PASSWORD env var)

    Will use ~/.pgpass if credentials not provided.

    Returns:
        wrds.Connection object
    """
    import os
    from pathlib import Path

    try:
        import wrds

        # Check for environment variables if not provided
        username = username or os.environ.get('WRDS_USERNAME')
        password = password or os.environ.get('WRDS_PASSWORD')

        # Try to read from .pgpass if password not provided
        if not password:
            pgpass_file = Path.home() / '.pgpass'
            if pgpass_file.exists():
                with open(pgpass_file, 'r') as f:
                    for line in f:
                        parts = line.strip().split(':')
                        if len(parts) >= 5 and 'wrds' in parts[0]:
                            # Format: host:port:database:username:password
                            pgpass_user = parts[3]
                            pgpass_pass = parts[4]
                            if not username:
                                username = pgpass_user
                            if username == pgpass_user:
                                password = pgpass_pass
                                logger.info(f"Using credentials from ~/.pgpass for user '{username}'")
                            break

        logger.info("Connecting to WRDS...")

        if username and password:
            # Use provided/discovered credentials
            db = wrds.Connection(wrds_username=username, wrds_password=password)
        else:
            # Will prompt interactively (won't work in non-interactive mode)
            logger.warning("No credentials found - will prompt interactively")
            db = wrds.Connection()

        logger.info("Connected successfully")
        return db
    except Exception as e:
        logger.error(f"Failed to connect to WRDS: {e}")
        logger.error("Make sure you have valid WRDS credentials")
        logger.error("Set WRDS_USERNAME and WRDS_PASSWORD environment variables, or run interactively")
        raise


def list_available_libraries(db):
    """List available WRDS libraries."""
    libraries = db.list_libraries()
    taq_libs = [lib for lib in libraries if 'taq' in lib.lower()]
    logger.info(f"TAQ-related libraries: {taq_libs}")
    return taq_libs


def get_taq_minute_bars(db, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    """
    Query TAQ data and aggregate to minute bars.

    Uses the TAQ Monthly consolidated trades table to build OHLCV minute bars.
    Queries data in weekly chunks to avoid timeouts.

    Args:
        db: WRDS connection
        symbol: Ticker symbol (e.g., 'SPY')
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)

    Returns:
        DataFrame with minute bars (timestamp, open, high, low, close, volume)
    """
    year = start_date[:4]
    logger.info(f"Querying {symbol} from {start_date} to {end_date} (TAQ Monthly {year})")

    # Parse dates
    start_dt = datetime.strptime(start_date, '%Y-%m-%d')
    end_dt = datetime.strptime(end_date, '%Y-%m-%d')

    # Query in weekly chunks to avoid timeouts
    all_bars = []
    current_start = start_dt

    while current_start <= end_dt:
        current_end = min(current_start + timedelta(days=6), end_dt)
        chunk_start = current_start.strftime('%Y-%m-%d')
        chunk_end = current_end.strftime('%Y-%m-%d')

        logger.info(f"  Fetching {chunk_start} to {chunk_end}...")

        query = f"""
        SELECT
            date,
            time_m as time,
            price,
            size as volume
        FROM taqm_{year}.ctm_{year}
        WHERE sym_root = '{symbol}'
          AND date BETWEEN '{chunk_start}' AND '{chunk_end}'
          AND price > 0
          AND size > 0
          AND tr_corr = '00'
        ORDER BY date, time_m
        """

        try:
            df = db.raw_sql(query)

            if not df.empty:
                # Create minute bars for this chunk
                df['timestamp'] = pd.to_datetime(df['date'].astype(str) + ' ' + df['time'].astype(str))
                df['minute'] = df['timestamp'].dt.floor('T')

                minute_bars = df.groupby('minute').agg({
                    'price': ['first', 'max', 'min', 'last'],
                    'volume': 'sum'
                }).reset_index()

                minute_bars.columns = ['timestamp', 'open', 'high', 'low', 'close', 'volume']
                all_bars.append(minute_bars)
                logger.info(f"    Got {len(df):,} trades -> {len(minute_bars):,} minute bars")

        except Exception as e:
            logger.error(f"    Query failed for {chunk_start} to {chunk_end}: {e}")
            # Try to reconnect
            try:
                db.connection.rollback()
            except:
                pass

        current_start = current_end + timedelta(days=1)

    if all_bars:
        combined = pd.concat(all_bars, ignore_index=True)
        combined = combined.sort_values('timestamp').drop_duplicates(subset='timestamp')
        logger.info(f"Total: {len(combined):,} minute bars")
        return combined
    else:
        logger.warning(f"No data retrieved for {symbol} {start_date} to {end_date}")
        return pd.DataFrame()


def try_alternative_query(db, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    """
    Try alternative TAQ table formats.

    WRDS TAQ data structure has changed over time, so we try multiple formats.
    """
    year = start_date[:4]
    logger.info("Trying alternative TAQ table format (per-day tables)...")

    # Try querying a specific day table
    # Format: taqm_YYYY.ctm_YYYYMMDD
    date_str = start_date.replace('-', '')
    query = f"""
    SELECT
        date,
        time_m,
        price,
        size
    FROM taqm_{year}.ctm_{date_str}
    WHERE sym_root = '{symbol}'
      AND price > 0
      AND size > 0
    ORDER BY time_m
    LIMIT 100
    """

    try:
        df = db.raw_sql(query)
        if not df.empty:
            logger.info(f"Alternative format (per-day table) worked, got {len(df)} rows")
        return df
    except Exception as e:
        logger.error(f"Alternative query also failed: {e}")
        return pd.DataFrame()


def get_wrds_intraday_indicators(db, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    """
    Query WRDS pre-computed intraday indicators as an alternative.

    WRDS provides pre-computed 5-minute, 15-minute, and 30-minute bars
    which may be easier to access than raw TAQ data.

    Args:
        db: WRDS connection
        symbol: Ticker symbol
        start_date: Start date
        end_date: End date

    Returns:
        DataFrame with intraday data
    """
    logger.info(f"Trying WRDS Intraday Indicators for {symbol}")

    # Check what's available
    try:
        # Try TAQ intraday indicators
        query = f"""
        SELECT *
        FROM wrdsapps_intraday.int_ind_{start_date[:4]}
        WHERE sym = '{symbol}'
          AND date BETWEEN '{start_date}' AND '{end_date}'
        ORDER BY date, time_interval
        """

        df = db.raw_sql(query)

        if not df.empty:
            logger.info(f"Got {len(df):,} intraday indicator observations")
            return df

    except Exception as e:
        logger.warning(f"Intraday indicators query failed: {e}")

    return pd.DataFrame()


def explore_taq_structure(db, year: int = 2020):
    """
    Explore available TAQ tables to understand the data structure.

    Useful for debugging and understanding what's available.
    """
    logger.info(f"Exploring TAQ structure for {year}...")

    # List TAQ tables
    try:
        tables = db.list_tables(library='taq_daily')
        taq_tables = [t for t in tables if str(year) in t]
        logger.info(f"TAQ tables for {year}: {taq_tables[:10]}")

        # Get column info for trades table
        if f'ctm_{year}' in tables:
            cols = db.describe_table(library='taq_daily', table=f'ctm_{year}')
            logger.info(f"Columns in ctm_{year}:\n{cols}")

    except Exception as e:
        logger.error(f"Error exploring TAQ: {e}")


def save_data(df: pd.DataFrame, filename: str) -> str:
    """Save DataFrame to parquet file."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    filepath = OUTPUT_DIR / filename

    df.to_parquet(filepath, index=False)
    file_size = filepath.stat().st_size
    logger.info(f"Saved {len(df):,} rows to {filepath} ({file_size/1024/1024:.2f} MB)")

    return str(filepath)


def download_all_periods(db):
    """Download SPY data for all Trump tweet periods."""
    all_data = []

    for period_name, date_ranges in DATE_RANGES.items():
        logger.info(f"\n{'='*60}")
        logger.info(f"Downloading {period_name}")
        logger.info('='*60)

        for start_date, end_date in date_ranges:
            year = start_date[:4]

            # Try main TAQ query
            df = get_taq_minute_bars(db, SYMBOL, start_date, end_date)

            if df.empty:
                # Try intraday indicators as fallback
                df = get_wrds_intraday_indicators(db, SYMBOL, start_date, end_date)

            if not df.empty:
                # Save yearly file
                save_data(df, f'spy_minute_{year}.parquet')
                all_data.append(df)

    # Combine all data
    if all_data:
        combined = pd.concat(all_data, ignore_index=True)
        combined = combined.sort_values('timestamp').drop_duplicates()
        save_data(combined, 'spy_minute.parquet')

        logger.info(f"\n{'='*60}")
        logger.info("DOWNLOAD COMPLETE")
        logger.info(f"Total minute bars: {len(combined):,}")
        logger.info(f"Date range: {combined['timestamp'].min()} to {combined['timestamp'].max()}")
        logger.info('='*60)

        return combined
    else:
        logger.warning("No data was downloaded")
        return pd.DataFrame()


def test_connection(username: str = None, password: str = None):
    """Test WRDS connection and explore available data."""
    db = connect_wrds(username, password)

    # List libraries
    logger.info("\nAvailable WRDS libraries related to TAQ:")
    list_available_libraries(db)

    # Explore TAQ structure
    explore_taq_structure(db, 2020)

    # Try a small query
    logger.info("\nTesting small query...")
    query = """
    SELECT COUNT(*) as cnt
    FROM taq_daily.ctm_2020
    WHERE sym_root = 'SPY'
      AND date = '2020-01-02'
    """
    try:
        result = db.raw_sql(query)
        logger.info(f"SPY trades on 2020-01-02: {result['cnt'].iloc[0]:,}")
    except Exception as e:
        logger.error(f"Test query failed: {e}")

    db.close()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Download SPY minute-level data from WRDS TAQ"
    )
    parser.add_argument(
        "--year",
        type=int,
        help="Download specific year only"
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Test connection only, don't download data"
    )
    parser.add_argument(
        "--explore",
        action="store_true",
        help="Explore available TAQ tables"
    )
    parser.add_argument(
        "--username",
        type=str,
        help="WRDS username (or set WRDS_USERNAME env var)"
    )
    parser.add_argument(
        "--password",
        type=str,
        help="WRDS password (or set WRDS_PASSWORD env var)"
    )
    args = parser.parse_args()

    if args.test:
        test_connection(args.username, args.password)
        return 0

    if args.explore:
        db = connect_wrds(args.username, args.password)
        explore_taq_structure(db, args.year or 2020)
        db.close()
        return 0

    # Connect and download
    db = connect_wrds(args.username, args.password)

    try:
        if args.year:
            # Download specific year
            start_date = f"{args.year}-01-01"
            end_date = f"{args.year}-12-31"
            df = get_taq_minute_bars(db, SYMBOL, start_date, end_date)
            if not df.empty:
                save_data(df, f'spy_minute_{args.year}.parquet')
        else:
            # Download all periods
            download_all_periods(db)
    finally:
        db.close()

    return 0


if __name__ == "__main__":
    sys.exit(main())
