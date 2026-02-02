#!/usr/bin/env python3
"""
Merge Trump Twitter Archive and Truth Social Data

Combines both datasets into a unified schema for classification.

Input:
    - raw/twitter_archive.csv (Twitter 2009-2021)
    - raw/truth_social.json (Truth Social 2022-present)

Output:
    - output/all_trump_posts.parquet

Author: Trump Dollar Project
Created: 2026-02-01
"""

import json
import pandas as pd
from datetime import datetime
from pathlib import Path

# Configuration
DATA_DIR = Path('/Users/jms2476/Dropbox/AI_coding/Trump')
RAW_DIR = DATA_DIR / 'raw'
OUTPUT_DIR = DATA_DIR / 'output'


def load_twitter_archive() -> pd.DataFrame:
    """Load and parse the Twitter archive CSV."""
    print("Loading Twitter archive...")

    filepath = RAW_DIR / 'twitter_archive.csv'

    # The CSV has complex quoting - parse manually
    # Format: ID, Time, Tweet URL, Tweet Text
    # Where Tweet Text may contain commas and is quoted
    rows = []
    with open(filepath, 'r', encoding='utf-8') as f:
        header = f.readline()  # Skip header
        for line in f:
            line = line.strip()
            if not line:
                continue
            # Split on first 3 commas only
            parts = line.split(', ', 3)
            if len(parts) >= 4:
                rows.append({
                    'id': parts[0],
                    'time': parts[1],
                    'url': parts[2],
                    'text': parts[3]
                })
            elif len(parts) == 3:
                # Missing text
                rows.append({
                    'id': parts[0],
                    'time': parts[1],
                    'url': parts[2],
                    'text': ''
                })

    df = pd.DataFrame(rows)
    print(f"  Raw columns: {df.columns.tolist()}")
    print(f"  Raw rows: {len(df):,}")

    # Standardize column names
    df.columns = ['id', 'time', 'url', 'text']

    # Parse timestamps
    df['timestamp_utc'] = pd.to_datetime(df['time'], format='%Y-%m-%d %H:%M', errors='coerce')

    # Add platform
    df['platform'] = 'twitter'

    # Determine term based on date
    def get_term(ts):
        if pd.isna(ts):
            return 'unknown'
        if ts < datetime(2017, 1, 20):
            return 'pre_office'
        elif ts <= datetime(2021, 1, 8):
            return 'first_term'
        else:
            return 'post_first_term'

    df['term'] = df['timestamp_utc'].apply(get_term)

    # Select final columns
    result = df[['id', 'platform', 'timestamp_utc', 'text', 'term']].copy()

    # Clean text - remove quotes if present
    result['text'] = result['text'].astype(str).str.strip('"')

    print(f"  Processed rows: {len(result):,}")
    print(f"  Date range: {result['timestamp_utc'].min()} to {result['timestamp_utc'].max()}")
    print(f"  Terms: {result['term'].value_counts().to_dict()}")

    return result


def load_truth_social() -> pd.DataFrame:
    """Load and parse Truth Social JSON."""
    print("\nLoading Truth Social data...")

    filepath = RAW_DIR / 'truth_social.json'
    with open(filepath, 'r') as f:
        data = json.load(f)

    print(f"  Raw records: {len(data):,}")

    # Convert to DataFrame
    df = pd.DataFrame(data)

    # Parse timestamps
    df['timestamp_utc'] = pd.to_datetime(df['created_at'], utc=True, errors='coerce')
    # Remove timezone info to match Twitter data
    df['timestamp_utc'] = df['timestamp_utc'].dt.tz_localize(None)

    # Add platform
    df['platform'] = 'truth_social'

    # All Truth Social is second term
    df['term'] = 'second_term'

    # Rename content to text
    df['text'] = df['content']

    # Select final columns
    result = df[['id', 'platform', 'timestamp_utc', 'text', 'term']].copy()

    # Convert id to string to match Twitter
    result['id'] = result['id'].astype(str)

    print(f"  Processed rows: {len(result):,}")
    print(f"  Date range: {result['timestamp_utc'].min()} to {result['timestamp_utc'].max()}")

    return result


def merge_datasets(twitter_df: pd.DataFrame, truth_df: pd.DataFrame) -> pd.DataFrame:
    """Merge Twitter and Truth Social datasets."""
    print("\nMerging datasets...")

    # Concatenate
    merged = pd.concat([twitter_df, truth_df], ignore_index=True)

    # Sort by timestamp
    merged = merged.sort_values('timestamp_utc').reset_index(drop=True)

    # Add a unique row ID
    merged['row_id'] = range(len(merged))

    print(f"  Total rows: {len(merged):,}")
    print(f"  By platform: {merged['platform'].value_counts().to_dict()}")
    print(f"  By term: {merged['term'].value_counts().to_dict()}")
    print(f"  Date range: {merged['timestamp_utc'].min()} to {merged['timestamp_utc'].max()}")

    # Check for empty text
    empty_text = merged['text'].isna() | (merged['text'] == '') | (merged['text'] == 'nan')
    print(f"  Empty text: {empty_text.sum():,}")

    return merged


def save_data(df: pd.DataFrame) -> str:
    """Save merged data to parquet."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    filepath = OUTPUT_DIR / 'all_trump_posts.parquet'
    df.to_parquet(filepath, index=False)

    file_size = filepath.stat().st_size / 1024 / 1024
    print(f"\nSaved to: {filepath}")
    print(f"File size: {file_size:.2f} MB")

    return str(filepath)


def main():
    """Main entry point."""
    print("=" * 60)
    print("TRUMP POSTS MERGER")
    print("=" * 60)

    # Load both datasets
    twitter_df = load_twitter_archive()
    truth_df = load_truth_social()

    # Merge
    merged_df = merge_datasets(twitter_df, truth_df)

    # Save
    output_path = save_data(merged_df)

    print("\n" + "=" * 60)
    print("MERGE COMPLETE")
    print("=" * 60)

    # Summary stats
    print(f"\nSummary:")
    print(f"  Twitter posts: {len(twitter_df):,}")
    print(f"  Truth Social posts: {len(truth_df):,}")
    print(f"  Total merged: {len(merged_df):,}")
    print(f"  Output: {output_path}")

    return merged_df


if __name__ == '__main__':
    main()
