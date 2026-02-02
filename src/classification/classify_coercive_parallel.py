#!/usr/bin/env python3
"""
Classify Trump Posts as Coercive or Not - PARALLEL VERSION

Uses OpenAI GPT-4o-mini with concurrent API calls for faster processing.
10 concurrent requests = ~10x speedup.

Features:
- Filters to presidential periods only
- 10 concurrent API calls
- Resume from existing checkpoint
- Progress tracking

Author: Trump Dollar Project
Created: 2026-02-01
"""

import os
import json
import asyncio
import time
import pandas as pd
from pathlib import Path
from datetime import datetime
from openai import AsyncOpenAI

# Configuration
DATA_DIR = Path('/Users/jms2476/Dropbox/AI_coding/Trump')
OUTPUT_DIR = DATA_DIR / 'output'
TEMP_DIR = DATA_DIR / 'temp'
CHECKPOINT_FILE = TEMP_DIR / 'classification_checkpoint.json'

# Presidential periods
FIRST_TERM_START = datetime(2016, 11, 8)
FIRST_TERM_END = datetime(2021, 1, 8)
SECOND_TERM_START = datetime(2024, 11, 5)

# Model settings
MODEL = "gpt-4o-mini"
MAX_CONCURRENT = 10  # Number of parallel requests
MAX_RETRIES = 3
CHECKPOINT_INTERVAL = 100

CLASSIFICATION_PROMPT = """Classify this social media post as either COERCIVE or NOT_COERCIVE.

COERCIVE means the post contains:
- Threats against foreign nations, leaders, or entities
- Economic coercion (tariff threats, sanctions threats, trade war rhetoric)
- Military threats or warnings
- Ultimatums or demands with implied consequences toward other countries

Post: "{text}"

Respond with ONLY one word: COERCIVE or NOT_COERCIVE"""


def load_data() -> pd.DataFrame:
    """Load the merged posts data, filtered to presidential periods."""
    filepath = OUTPUT_DIR / 'all_trump_posts.parquet'
    df = pd.read_parquet(filepath)
    print(f"Loaded {len(df):,} total posts")

    df['timestamp_utc'] = pd.to_datetime(df['timestamp_utc'])

    first_term = (df['timestamp_utc'] >= FIRST_TERM_START) & (df['timestamp_utc'] <= FIRST_TERM_END)
    second_term = df['timestamp_utc'] >= SECOND_TERM_START

    df = df[first_term | second_term].copy()
    df = df.reset_index(drop=True)
    df['row_id'] = range(len(df))

    print(f"Filtered to presidential periods: {len(df):,} posts")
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


async def classify_post(client: AsyncOpenAI, row_id: str, text: str, semaphore: asyncio.Semaphore) -> tuple:
    """Classify a single post with rate limiting."""
    async with semaphore:
        if not text or text.strip() == '' or text == 'nan':
            return (row_id, 'SKIPPED_EMPTY', False)

        prompt = CLASSIFICATION_PROMPT.format(text=text[:2000])

        for attempt in range(MAX_RETRIES):
            try:
                response = await client.chat.completions.create(
                    model=MODEL,
                    max_tokens=10,
                    messages=[{"role": "user", "content": prompt}]
                )
                result = response.choices[0].message.content.strip().upper()
                is_coercive = 'COERCIVE' in result and 'NOT' not in result
                return (row_id, result, is_coercive)

            except Exception as e:
                if attempt < MAX_RETRIES - 1:
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff
                else:
                    return (row_id, f'ERROR: {str(e)[:50]}', False)

        return (row_id, 'ERROR', False)


async def classify_batch(client: AsyncOpenAI, batch: list, semaphore: asyncio.Semaphore) -> list:
    """Classify a batch of posts concurrently."""
    tasks = [
        classify_post(client, str(row['row_id']), str(row['text']), semaphore)
        for row in batch
    ]
    return await asyncio.gather(*tasks)


async def classify_all_posts(df: pd.DataFrame) -> pd.DataFrame:
    """Classify all posts with concurrent API calls."""
    client = AsyncOpenAI()
    semaphore = asyncio.Semaphore(MAX_CONCURRENT)

    checkpoint = load_checkpoint()
    results = checkpoint['results']

    # Find posts that still need classification
    pending_rows = []
    for _, row in df.iterrows():
        row_id = str(row['row_id'])
        if row_id not in results:
            pending_rows.append(row.to_dict())

    total = len(df)
    already_done = len(results)
    remaining = len(pending_rows)

    print(f"\nClassifying posts (parallel mode, {MAX_CONCURRENT} concurrent)...")
    print(f"  Already classified: {already_done:,}")
    print(f"  Remaining: {remaining:,}")
    print(f"  Total: {total:,}")

    if remaining == 0:
        print("All posts already classified!")
    else:
        start_time = time.time()
        batch_size = 50  # Process in batches for checkpointing

        for i in range(0, len(pending_rows), batch_size):
            batch = pending_rows[i:i + batch_size]
            batch_results = await classify_batch(client, batch, semaphore)

            # Store results
            for row_id, raw_response, is_coercive in batch_results:
                results[row_id] = {
                    'classification_raw': raw_response,
                    'is_coercive': is_coercive
                }

            # Progress
            done = already_done + i + len(batch)
            elapsed = time.time() - start_time
            rate = (i + len(batch)) / elapsed if elapsed > 0 else 0
            remaining_time = (remaining - i - len(batch)) / rate if rate > 0 else 0
            coercive_count = sum(1 for r in results.values() if r['is_coercive'])

            print(f"  [{done:,}/{total:,}] {rate:.1f} posts/sec, "
                  f"~{remaining_time/60:.1f}min left, "
                  f"{coercive_count:,} coercive")

            # Checkpoint
            save_checkpoint({'last_index': done - 1, 'results': results})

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
    print(f"\nSaved to: {filepath}")
    return str(filepath)


def print_summary(df: pd.DataFrame):
    """Print classification summary."""
    print("\n" + "=" * 60)
    print("CLASSIFICATION SUMMARY")
    print("=" * 60)

    total = len(df)
    coercive = df['is_coercive'].sum()

    print(f"\nTotal posts: {total:,}")
    print(f"Coercive: {coercive:,} ({100*coercive/total:.1f}%)")
    print(f"Not coercive: {total - coercive:,}")

    print(f"\nBy platform:")
    for platform in df['platform'].unique():
        subset = df[df['platform'] == platform]
        c = subset['is_coercive'].sum()
        print(f"  {platform}: {c:,}/{len(subset):,} ({100*c/len(subset):.1f}%)")

    # Sample coercive posts
    coercive_posts = df[df['is_coercive']]
    if len(coercive_posts) > 0:
        print(f"\nSample coercive posts:")
        for _, row in coercive_posts.sample(min(5, len(coercive_posts))).iterrows():
            print(f"  [{str(row['timestamp_utc'])[:10]}] {str(row['text'])[:80]}...")


async def main():
    """Main entry point."""
    print("=" * 60)
    print("TRUMP POST CLASSIFICATION (PARALLEL)")
    print(f"Model: {MODEL}, Concurrency: {MAX_CONCURRENT}")
    print("=" * 60)

    if not os.environ.get('OPENAI_API_KEY'):
        print("\nERROR: OPENAI_API_KEY not set")
        return

    df = load_data()
    df = await classify_all_posts(df)
    save_results(df)
    print_summary(df)

    print("\n" + "=" * 60)
    print("CLASSIFICATION COMPLETE")
    print("=" * 60)


if __name__ == '__main__':
    asyncio.run(main())
