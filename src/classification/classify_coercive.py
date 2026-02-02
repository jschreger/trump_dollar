#!/usr/bin/env python3
"""
Classify Trump Posts as Coercive or Not

Uses OpenAI GPT-4o-mini to classify each post as coercive (threats, economic coercion,
ultimatums against foreign nations) or not coercive.

Features:
- Filters to presidential periods only (Nov 2016 - Jan 2021, Nov 2024 - present)
- Batch processing with checkpoints
- Resume capability if interrupted
- Progress tracking

Input:
    - output/all_trump_posts.parquet

Output:
    - output/trump_posts_presidential_classified.parquet

Author: Trump Dollar Project
Created: 2026-02-01
"""

import os
import json
import time
import pandas as pd
from pathlib import Path
from datetime import datetime
from openai import OpenAI

# Configuration
DATA_DIR = Path('/Users/jms2476/Dropbox/AI_coding/Trump')
OUTPUT_DIR = DATA_DIR / 'output'
TEMP_DIR = DATA_DIR / 'temp'
CHECKPOINT_FILE = TEMP_DIR / 'classification_checkpoint.json'

# Presidential periods
FIRST_TERM_START = datetime(2016, 11, 8)   # Election day
FIRST_TERM_END = datetime(2021, 1, 8)      # Twitter suspension
SECOND_TERM_START = datetime(2024, 11, 5)  # Election day

# Model settings
MODEL = "gpt-4o-mini"
MAX_RETRIES = 3
RETRY_DELAY = 5  # seconds
CHECKPOINT_INTERVAL = 100  # Save every N posts

# Classification prompt
CLASSIFICATION_PROMPT = """Classify this social media post as either COERCIVE or NOT_COERCIVE.

COERCIVE means the post contains:
- Threats against foreign nations, leaders, or entities
- Economic coercion (tariff threats, sanctions threats, trade war rhetoric)
- Military threats or warnings
- Ultimatums or demands with implied consequences toward other countries
- Threats to withdraw from international agreements or alliances

NOT_COERCIVE includes:
- Domestic policy statements
- Campaign rhetoric about opponents
- Personal attacks on individuals
- General commentary or opinions
- Retweets without added coercive content

Post: "{text}"

Respond with ONLY one word: COERCIVE or NOT_COERCIVE"""


def load_data() -> pd.DataFrame:
    """Load the merged posts data, filtered to presidential periods."""
    filepath = OUTPUT_DIR / 'all_trump_posts.parquet'
    df = pd.read_parquet(filepath)
    print(f"Loaded {len(df):,} total posts")

    # Ensure timestamp is datetime
    df['timestamp_utc'] = pd.to_datetime(df['timestamp_utc'])

    # Filter to presidential periods
    first_term = (df['timestamp_utc'] >= FIRST_TERM_START) & (df['timestamp_utc'] <= FIRST_TERM_END)
    second_term = df['timestamp_utc'] >= SECOND_TERM_START

    df = df[first_term | second_term].copy()
    df = df.reset_index(drop=True)
    df['row_id'] = range(len(df))  # Re-index for checkpointing

    print(f"Filtered to presidential periods: {len(df):,} posts")
    print(f"  First term (Nov 2016 - Jan 2021): {first_term.sum():,}")
    print(f"  Second term (Nov 2024 - present): {second_term.sum():,}")

    return df


def load_checkpoint() -> dict:
    """Load checkpoint if it exists."""
    if CHECKPOINT_FILE.exists():
        with open(CHECKPOINT_FILE, 'r') as f:
            return json.load(f)
    return {'last_index': -1, 'results': {}}


def save_checkpoint(checkpoint: dict):
    """Save checkpoint."""
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    with open(CHECKPOINT_FILE, 'w') as f:
        json.dump(checkpoint, f)


def classify_post(client: OpenAI, text: str) -> tuple[str, bool]:
    """
    Classify a single post using OpenAI GPT-5.2 Instant.

    Returns:
        tuple of (raw_response, is_coercive)
    """
    if not text or text.strip() == '' or text == 'nan':
        return ('SKIPPED_EMPTY', False)

    prompt = CLASSIFICATION_PROMPT.format(text=text[:2000])  # Truncate very long posts

    for attempt in range(MAX_RETRIES):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                max_tokens=10,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            result = response.choices[0].message.content.strip().upper()

            # Parse response
            is_coercive = 'COERCIVE' in result and 'NOT' not in result

            return (result, is_coercive)

        except Exception as e:
            error_str = str(e).lower()
            if 'rate' in error_str or 'limit' in error_str:
                print(f"  Rate limit hit, waiting {RETRY_DELAY * (attempt + 1)}s...")
                time.sleep(RETRY_DELAY * (attempt + 1))
            else:
                print(f"  Error: {e}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(RETRY_DELAY)

    return ('ERROR', False)


def classify_all_posts(df: pd.DataFrame, resume: bool = True) -> pd.DataFrame:
    """
    Classify all posts in the DataFrame.

    Args:
        df: DataFrame with posts
        resume: Whether to resume from checkpoint

    Returns:
        DataFrame with classification columns added
    """
    # Initialize client
    client = OpenAI()

    # Load checkpoint if resuming
    checkpoint = load_checkpoint() if resume else {'last_index': -1, 'results': {}}
    start_index = checkpoint['last_index'] + 1
    results = checkpoint['results']

    total = len(df)
    print(f"\nClassifying posts...")
    print(f"  Starting from index: {start_index}")
    print(f"  Total posts: {total:,}")
    print(f"  Already classified: {len(results):,}")
    print(f"  Remaining: {total - start_index:,}")

    start_time = datetime.now()

    for i in range(start_index, total):
        row = df.iloc[i]
        row_id = str(row['row_id'])

        # Skip if already classified
        if row_id in results:
            continue

        text = str(row['text'])

        # Classify
        raw_response, is_coercive = classify_post(client, text)

        # Store result
        results[row_id] = {
            'classification_raw': raw_response,
            'is_coercive': is_coercive
        }

        # Progress reporting
        if (i + 1) % 10 == 0:
            elapsed = (datetime.now() - start_time).total_seconds()
            rate = (i - start_index + 1) / elapsed if elapsed > 0 else 0
            remaining = (total - i - 1) / rate if rate > 0 else 0
            coercive_count = sum(1 for r in results.values() if r['is_coercive'])
            print(f"  [{i+1:,}/{total:,}] {rate:.1f} posts/sec, "
                  f"~{remaining/60:.0f}min remaining, "
                  f"{coercive_count:,} coercive so far")

        # Checkpoint
        if (i + 1) % CHECKPOINT_INTERVAL == 0:
            checkpoint['last_index'] = i
            checkpoint['results'] = results
            save_checkpoint(checkpoint)
            print(f"  Checkpoint saved at index {i}")

    # Final checkpoint
    checkpoint['last_index'] = total - 1
    checkpoint['results'] = results
    save_checkpoint(checkpoint)

    # Add results to DataFrame
    df['classification_raw'] = df['row_id'].astype(str).map(
        lambda x: results.get(x, {}).get('classification_raw', 'MISSING')
    )
    df['is_coercive'] = df['row_id'].astype(str).map(
        lambda x: results.get(x, {}).get('is_coercive', False)
    )

    return df


def save_results(df: pd.DataFrame) -> str:
    """Save classified data."""
    filepath = OUTPUT_DIR / 'trump_posts_presidential_classified.parquet'
    df.to_parquet(filepath, index=False)

    file_size = filepath.stat().st_size / 1024 / 1024
    print(f"\nSaved to: {filepath}")
    print(f"File size: {file_size:.2f} MB")

    return str(filepath)


def print_summary(df: pd.DataFrame):
    """Print classification summary."""
    print("\n" + "=" * 60)
    print("CLASSIFICATION SUMMARY")
    print("=" * 60)

    total = len(df)
    coercive = df['is_coercive'].sum()
    not_coercive = total - coercive

    print(f"\nOverall:")
    print(f"  Total posts: {total:,}")
    print(f"  Coercive: {coercive:,} ({100*coercive/total:.1f}%)")
    print(f"  Not coercive: {not_coercive:,} ({100*not_coercive/total:.1f}%)")

    print(f"\nBy platform:")
    for platform in df['platform'].unique():
        subset = df[df['platform'] == platform]
        coercive_count = subset['is_coercive'].sum()
        print(f"  {platform}: {coercive_count:,}/{len(subset):,} coercive "
              f"({100*coercive_count/len(subset):.1f}%)")

    print(f"\nBy term:")
    for term in ['pre_office', 'first_term', 'second_term']:
        subset = df[df['term'] == term]
        if len(subset) > 0:
            coercive_count = subset['is_coercive'].sum()
            print(f"  {term}: {coercive_count:,}/{len(subset):,} coercive "
                  f"({100*coercive_count/len(subset):.1f}%)")

    # Sample coercive posts
    coercive_posts = df[df['is_coercive']]
    if len(coercive_posts) > 0:
        print(f"\nSample coercive posts:")
        for _, row in coercive_posts.sample(min(5, len(coercive_posts))).iterrows():
            text = str(row['text'])[:100]
            print(f"  [{row['timestamp_utc']}] {text}...")


def main():
    """Main entry point."""
    print("=" * 60)
    print("TRUMP POST CLASSIFICATION")
    print(f"Model: {MODEL}")
    print("=" * 60)

    # Check for API key
    if not os.environ.get('OPENAI_API_KEY'):
        print("\nERROR: OPENAI_API_KEY environment variable not set")
        print("Please set it with: export OPENAI_API_KEY='your-key'")
        return

    # Load data
    df = load_data()

    # Classify
    df = classify_all_posts(df)

    # Save
    save_results(df)

    # Summary
    print_summary(df)

    print("\n" + "=" * 60)
    print("CLASSIFICATION COMPLETE")
    print("=" * 60)


if __name__ == '__main__':
    main()
