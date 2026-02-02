#!/usr/bin/env python3
"""
Event Study Analysis: Market Reactions to Coercive Trump Tweets

This script analyzes SPY minute-level returns around coercive Trump tweets
to measure immediate market reactions.

Methodology:
1. For each coercive tweet, find the nearest trading minute
2. Calculate returns over various windows: [0,+5], [0,+15], [0,+30], [0,+60] minutes
3. Aggregate across all events and compute statistical significance
4. Separate analysis for market hours vs pre-market/after-hours tweets

Author: Trump Dollar Project
Created: 2026-02-01
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
import pytz
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# Configuration
DATA_DIR = Path('/Users/jms2476/Dropbox/AI_coding/Trump')
OUTPUT_DIR = DATA_DIR / 'output'
RESULTS_DIR = DATA_DIR / 'results'
RAW_DIR = DATA_DIR / 'raw'

# Timezone
ET = pytz.timezone('America/New_York')
UTC = pytz.UTC

# Market hours (Eastern Time)
MARKET_OPEN = 9 * 60 + 30   # 9:30 AM in minutes
MARKET_CLOSE = 16 * 60       # 4:00 PM in minutes
PREMARKET_OPEN = 4 * 60      # 4:00 AM in minutes


def load_data():
    """Load coercive tweets and SPY minute bars."""

    # Load classified posts
    posts_path = OUTPUT_DIR / 'trump_posts_presidential_classified.parquet'
    posts = pd.read_parquet(posts_path)
    posts['timestamp_utc'] = pd.to_datetime(posts['timestamp_utc'])

    # Filter to coercive only
    coercive = posts[posts['is_coercive'] == True].copy()
    print(f"Loaded {len(coercive):,} coercive posts")

    # Load SPY minute bars
    spy_path = RAW_DIR / 'spy_minute_coercive_days.parquet'
    spy = pd.read_parquet(spy_path)
    spy['timestamp'] = pd.to_datetime(spy['timestamp'])
    print(f"Loaded {len(spy):,} SPY minute bars")

    return coercive, spy


def convert_to_et(ts):
    """Convert timestamp to Eastern Time."""
    if ts.tzinfo is None:
        ts = UTC.localize(ts)
    return ts.astimezone(ET)


def get_market_session(ts_et):
    """Determine market session: 'premarket', 'regular', 'afterhours', 'closed'."""
    minutes = ts_et.hour * 60 + ts_et.minute
    weekday = ts_et.weekday()

    if weekday >= 5:  # Weekend
        return 'closed'
    elif minutes < PREMARKET_OPEN:
        return 'closed'
    elif minutes < MARKET_OPEN:
        return 'premarket'
    elif minutes < MARKET_CLOSE:
        return 'regular'
    else:
        return 'afterhours'


def clean_spy_data(spy_df):
    """Clean SPY data by removing bad ticks and outliers.

    Bad ticks are identified by close prices that deviate more than 2%
    from the rolling median of surrounding bars.
    """
    spy_clean = spy_df.copy()

    # Calculate rolling median of close prices (5 bars each side)
    spy_clean = spy_clean.sort_values('timestamp')
    spy_clean['rolling_med'] = spy_clean['close'].rolling(window=11, center=True, min_periods=3).median()

    # Calculate percent deviation from rolling median
    spy_clean['pct_dev'] = abs(spy_clean['close'] - spy_clean['rolling_med']) / spy_clean['rolling_med'] * 100

    # Flag bad ticks (more than 2% deviation from local median)
    bad_ticks = spy_clean['pct_dev'] > 2.0
    n_bad = bad_ticks.sum()

    if n_bad > 0:
        print(f"  Identified {n_bad} bad ticks (>2% deviation from rolling median)")
        spy_clean.loc[bad_ticks, 'close'] = spy_clean.loc[bad_ticks, 'rolling_med']

    # Clean up temporary columns
    spy_clean = spy_clean.drop(columns=['rolling_med', 'pct_dev'])

    return spy_clean


def find_nearest_bar(spy_df, tweet_ts, date):
    """Find the nearest SPY bar to a tweet timestamp."""

    # Filter to same date
    day_bars = spy_df[spy_df['date'] == date].copy()
    if day_bars.empty:
        return None, None

    # Find nearest timestamp
    day_bars['time_diff'] = abs((day_bars['timestamp'] - tweet_ts).dt.total_seconds())
    nearest_idx = day_bars['time_diff'].idxmin()
    nearest_bar = day_bars.loc[nearest_idx]

    return nearest_bar, nearest_idx


def calculate_returns(spy_df, start_idx, windows=[5, 15, 30, 60]):
    """Calculate returns over specified minute windows from start index.

    Returns are validated - extreme values (>3% in 15 min) are flagged but retained
    for manual inspection.
    """

    results = {}
    start_bar = spy_df.loc[start_idx]
    start_price = start_bar['close']
    start_ts = start_bar['timestamp']

    # Sanity check thresholds (% return)
    # These thresholds are set to filter bad ticks while allowing real volatility
    # During extreme market events (e.g., April 2025 tariffs), 15-min moves of 5%+ occurred
    MAX_RETURN_THRESHOLD = {5: 2.0, 15: 8.0, 30: 10.0, 60: 12.0}

    for window in windows:
        # Find bar at start + window minutes
        target_ts = start_ts + timedelta(minutes=window)

        # Get bars after start
        future_bars = spy_df[spy_df['timestamp'] > start_ts].copy()
        if future_bars.empty:
            results[f'ret_{window}m'] = np.nan
            continue

        # Find closest bar to target time
        future_bars['time_diff'] = abs((future_bars['timestamp'] - target_ts).dt.total_seconds())

        # Only use if within 2 minutes of target
        closest = future_bars.loc[future_bars['time_diff'].idxmin()]
        if closest['time_diff'] <= 120:  # Within 2 minutes
            end_price = closest['close']
            ret = (end_price - start_price) / start_price * 100  # Percentage

            # Validation: flag extreme returns
            threshold = MAX_RETURN_THRESHOLD.get(window, 5.0)
            if abs(ret) > threshold:
                # Likely bad data - set to NaN
                results[f'ret_{window}m'] = np.nan
                results[f'ret_{window}m_extreme'] = ret  # Keep for reference
            else:
                results[f'ret_{window}m'] = ret
        else:
            results[f'ret_{window}m'] = np.nan

    return results


def run_event_study(coercive, spy):
    """Run event study for all coercive tweets."""

    print("\n" + "=" * 60)
    print("RUNNING EVENT STUDY")
    print("=" * 60)

    # Clean SPY data to remove bad ticks
    print("Cleaning SPY data...")
    spy = clean_spy_data(spy)

    # Ensure SPY has proper index
    spy = spy.reset_index(drop=True)

    results = []
    windows = [5, 15, 30, 60]

    for idx, tweet in coercive.iterrows():
        tweet_ts = tweet['timestamp_utc']
        tweet_ts_et = convert_to_et(tweet_ts)
        tweet_date = tweet_ts_et.date()
        session = get_market_session(tweet_ts_et)

        # Convert tweet timestamp to naive (for comparison with SPY)
        tweet_ts_naive = tweet_ts.replace(tzinfo=None)

        # Find nearest bar
        nearest_bar, bar_idx = find_nearest_bar(spy, tweet_ts_naive, tweet_date)

        if nearest_bar is None:
            continue

        # Calculate returns
        returns = calculate_returns(spy, bar_idx, windows)

        result = {
            'tweet_id': tweet.get('id', idx),
            'timestamp': tweet_ts,
            'timestamp_et': tweet_ts_et,
            'date': tweet_date,
            'session': session,
            'text': str(tweet['text'])[:100],
            'spy_price': nearest_bar['close'],
            'minutes_to_bar': abs((nearest_bar['timestamp'] - tweet_ts_naive).total_seconds() / 60),
            **returns
        }
        results.append(result)

    df = pd.DataFrame(results)
    print(f"\nProcessed {len(df):,} events with market data")

    return df


def analyze_results(events_df):
    """Compute aggregate statistics from event study."""

    print("\n" + "=" * 60)
    print("EVENT STUDY RESULTS")
    print("=" * 60)

    windows = ['ret_5m', 'ret_15m', 'ret_30m', 'ret_60m']

    # Overall statistics
    print("\n### Overall Results (All Sessions)")
    print("-" * 50)

    stats_rows = []
    for col in windows:
        data = events_df[col].dropna()
        if len(data) < 10:
            continue

        mean = data.mean()
        std = data.std()
        n = len(data)
        t_stat, p_value = stats.ttest_1samp(data, 0)

        row = {
            'Window': col.replace('ret_', '').replace('m', ' min'),
            'N': n,
            'Mean (%)': f"{mean:.4f}",
            'Std (%)': f"{std:.4f}",
            't-stat': f"{t_stat:.3f}",
            'p-value': f"{p_value:.4f}",
            'Significant': '***' if p_value < 0.01 else ('**' if p_value < 0.05 else ('*' if p_value < 0.10 else ''))
        }
        stats_rows.append(row)

        print(f"  {col.replace('ret_', '').replace('m', ' min'):>8}: "
              f"mean={mean:+.4f}%, n={n}, t={t_stat:.2f}, p={p_value:.4f} {row['Significant']}")

    overall_stats = pd.DataFrame(stats_rows)

    # By session
    print("\n### Results by Market Session")
    print("-" * 50)

    session_stats = []
    for session in ['regular', 'premarket', 'afterhours']:
        subset = events_df[events_df['session'] == session]
        if len(subset) < 10:
            print(f"  {session}: insufficient data (n={len(subset)})")
            continue

        for col in windows:
            data = subset[col].dropna()
            if len(data) < 5:
                continue

            mean = data.mean()
            t_stat, p_value = stats.ttest_1samp(data, 0) if len(data) > 1 else (0, 1)

            session_stats.append({
                'Session': session,
                'Window': col.replace('ret_', '').replace('m', ' min'),
                'N': len(data),
                'Mean (%)': mean,
                'p-value': p_value
            })

        print(f"\n  {session.upper()} (n={len(subset)}):")
        for col in windows:
            data = subset[col].dropna()
            if len(data) < 5:
                continue
            mean = data.mean()
            t_stat, p_value = stats.ttest_1samp(data, 0) if len(data) > 1 else (0, 1)
            sig = '***' if p_value < 0.01 else ('**' if p_value < 0.05 else ('*' if p_value < 0.10 else ''))
            print(f"    {col.replace('ret_', '').replace('m', ' min'):>8}: mean={mean:+.4f}%, p={p_value:.4f} {sig}")

    session_df = pd.DataFrame(session_stats)

    # By term
    print("\n### Results by Presidential Term")
    print("-" * 50)

    events_df['term'] = events_df['date'].apply(
        lambda d: 'first' if d < datetime(2021, 1, 20).date() else 'second'
    )

    for term in ['first', 'second']:
        subset = events_df[events_df['term'] == term]
        if len(subset) < 10:
            print(f"  {term}: insufficient data (n={len(subset)})")
            continue

        date_range = f"{subset['date'].min()} to {subset['date'].max()}"
        print(f"\n  {term.upper()} TERM ({date_range}, n={len(subset)}):")

        for col in windows:
            data = subset[col].dropna()
            if len(data) < 5:
                continue
            mean = data.mean()
            t_stat, p_value = stats.ttest_1samp(data, 0) if len(data) > 1 else (0, 1)
            sig = '***' if p_value < 0.01 else ('**' if p_value < 0.05 else ('*' if p_value < 0.10 else ''))
            print(f"    {col.replace('ret_', '').replace('m', ' min'):>8}: mean={mean:+.4f}%, p={p_value:.4f} {sig}")

    # Negative vs positive returns
    print("\n### Distribution of Returns")
    print("-" * 50)

    for col in windows:
        data = events_df[col].dropna()
        if len(data) < 10:
            continue

        neg = (data < 0).sum()
        pos = (data > 0).sum()
        zero = (data == 0).sum()

        print(f"  {col.replace('ret_', '').replace('m', ' min'):>8}: "
              f"negative={neg} ({100*neg/len(data):.1f}%), "
              f"positive={pos} ({100*pos/len(data):.1f}%)")

    return overall_stats, session_df


def save_results(events_df, overall_stats):
    """Save results to files."""

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Save full event data
    events_path = RESULTS_DIR / 'event_study_results.csv'
    events_df.to_csv(events_path, index=False)
    print(f"\nSaved event details to: {events_path}")

    # Save summary stats
    stats_path = RESULTS_DIR / 'event_study_summary.csv'
    overall_stats.to_csv(stats_path, index=False)
    print(f"Saved summary stats to: {stats_path}")

    return events_path, stats_path


def print_sample_events(events_df, n=10):
    """Print sample of most negative events."""

    print("\n" + "=" * 60)
    print("SAMPLE: MOST NEGATIVE MARKET REACTIONS (30-min window)")
    print("=" * 60)

    # Sort by 30-minute return
    sorted_df = events_df.dropna(subset=['ret_30m']).sort_values('ret_30m')

    for i, (_, row) in enumerate(sorted_df.head(n).iterrows()):
        print(f"\n{i+1}. [{row['date']}] {row['session']} | Return: {row['ret_30m']:+.3f}%")
        print(f"   {row['text']}...")


def main():
    """Main entry point."""

    print("=" * 60)
    print("TRUMP COERCIVE TWEETS - EVENT STUDY ANALYSIS")
    print("=" * 60)

    # Load data
    coercive, spy = load_data()

    # Run event study
    events_df = run_event_study(coercive, spy)

    # Analyze results
    overall_stats, session_df = analyze_results(events_df)

    # Print sample events
    print_sample_events(events_df)

    # Save results
    save_results(events_df, overall_stats)

    print("\n" + "=" * 60)
    print("EVENT STUDY COMPLETE")
    print("=" * 60)

    return events_df, overall_stats


if __name__ == '__main__':
    events_df, stats = main()
