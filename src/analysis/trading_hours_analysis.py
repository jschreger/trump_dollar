#!/usr/bin/env python3
"""
Trading Hours Analysis: Referee Revision Response

This script addresses the referee concern that ~40% of coercive tweets occur
outside regular trading hours. We categorize tweets by timing and analyze
market effects for each category.

Timing Categories:
1. Regular trading hours (9:30 AM - 4:00 PM ET)
2. Pre-market (4:00 AM - 9:30 AM ET)
3. After-hours (4:00 PM - 8:00 PM ET)
4. Overnight/Weekend (outside trading sessions)

Author: Trump Dollar Project
Created: 2026-02-02
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, time
import pytz
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# Configuration
DATA_DIR = Path('/Users/jms2476/Dropbox/AI_coding/Trump')
OUTPUT_DIR = DATA_DIR / 'output'
RESULTS_DIR = DATA_DIR / 'results'

# Timezone
ET = pytz.timezone('America/New_York')
UTC = pytz.UTC


def load_data():
    """Load classified posts and event study results."""

    # Load classified posts
    posts_path = OUTPUT_DIR / 'trump_posts_presidential_classified.parquet'
    posts = pd.read_parquet(posts_path)
    posts['timestamp_utc'] = pd.to_datetime(posts['timestamp_utc'])

    # Filter to coercive only
    coercive = posts[posts['is_coercive'] == True].copy()
    print(f"Loaded {len(coercive):,} coercive posts")

    # Load event study results
    events_path = RESULTS_DIR / 'event_study_results.csv'
    events = pd.read_csv(events_path)
    events['timestamp'] = pd.to_datetime(events['timestamp'], format='mixed')
    events['timestamp_et'] = pd.to_datetime(events['timestamp_et'], format='mixed')
    events['date'] = pd.to_datetime(events['date']).dt.date
    print(f"Loaded {len(events):,} event study results")

    return coercive, events


def convert_to_et(ts):
    """Convert timestamp to Eastern Time."""
    if ts.tzinfo is None:
        ts = UTC.localize(ts)
    return ts.astimezone(ET)


def categorize_trading_session(ts_et):
    """
    Categorize timestamp into detailed trading session.

    Categories:
    - 'regular': 9:30 AM - 4:00 PM ET on weekdays
    - 'premarket': 4:00 AM - 9:30 AM ET on weekdays
    - 'afterhours': 4:00 PM - 8:00 PM ET on weekdays
    - 'overnight_weekend': All other times (8 PM - 4 AM, weekends)
    """
    if isinstance(ts_et, str):
        ts_et = pd.to_datetime(ts_et)

    weekday = ts_et.weekday()
    hour = ts_et.hour
    minute = ts_et.minute
    time_minutes = hour * 60 + minute

    # Weekend (Saturday=5, Sunday=6)
    if weekday >= 5:
        return 'overnight_weekend'

    # Weekday timing
    premarket_start = 4 * 60      # 4:00 AM = 240 minutes
    market_open = 9 * 60 + 30     # 9:30 AM = 570 minutes
    market_close = 16 * 60        # 4:00 PM = 960 minutes
    afterhours_end = 20 * 60      # 8:00 PM = 1200 minutes

    if time_minutes < premarket_start:
        return 'overnight_weekend'
    elif time_minutes < market_open:
        return 'premarket'
    elif time_minutes < market_close:
        return 'regular'
    elif time_minutes < afterhours_end:
        return 'afterhours'
    else:
        return 'overnight_weekend'


def analyze_by_trading_hours(events_df):
    """
    Analyze event study results by trading session category.

    Returns detailed statistics for each timing category.
    """

    print("\n" + "=" * 70)
    print("TRADING HOURS ANALYSIS - REFEREE REVISION")
    print("=" * 70)

    # First, categorize by trading session using timestamp_et
    events_df = events_df.copy()
    events_df['trading_session'] = events_df['timestamp_et'].apply(categorize_trading_session)

    # Show distribution
    print("\n### Distribution of Coercive Tweets by Trading Session")
    print("-" * 50)
    session_counts = events_df['trading_session'].value_counts()
    total = len(events_df)

    for session in ['regular', 'premarket', 'afterhours', 'overnight_weekend']:
        count = session_counts.get(session, 0)
        pct = 100 * count / total
        print(f"  {session:20s}: {count:4d} ({pct:5.1f}%)")

    # Calculate statistics for each session
    windows = ['ret_5m', 'ret_15m', 'ret_30m', 'ret_60m']
    results_list = []

    print("\n### Market Returns by Trading Session")
    print("-" * 70)

    for session in ['regular', 'premarket', 'afterhours', 'overnight_weekend']:
        subset = events_df[events_df['trading_session'] == session]
        n_total = len(subset)

        print(f"\n{session.upper()} (N={n_total}):")

        for window in windows:
            data = subset[window].dropna()
            n = len(data)

            if n < 5:
                print(f"  {window:10s}: insufficient data (n={n})")
                results_list.append({
                    'trading_session': session,
                    'window': window.replace('ret_', '').replace('m', '_min'),
                    'n_total': n_total,
                    'n_valid': n,
                    'mean_return_pct': np.nan,
                    'std_return_pct': np.nan,
                    't_stat': np.nan,
                    'p_value': np.nan,
                    'significant_10pct': False,
                    'significant_5pct': False,
                    'significant_1pct': False
                })
                continue

            mean = data.mean()
            std = data.std()
            t_stat, p_value = stats.ttest_1samp(data, 0)

            sig_1 = p_value < 0.01
            sig_5 = p_value < 0.05
            sig_10 = p_value < 0.10

            sig_stars = '***' if sig_1 else ('**' if sig_5 else ('*' if sig_10 else ''))

            results_list.append({
                'trading_session': session,
                'window': window.replace('ret_', '').replace('m', '_min'),
                'n_total': n_total,
                'n_valid': n,
                'mean_return_pct': mean,
                'std_return_pct': std,
                't_stat': t_stat,
                'p_value': p_value,
                'significant_10pct': sig_10,
                'significant_5pct': sig_5,
                'significant_1pct': sig_1
            })

            print(f"  {window:10s}: mean={mean:+.4f}%, std={std:.4f}%, n={n}, "
                  f"t={t_stat:+.3f}, p={p_value:.4f} {sig_stars}")

    results_df = pd.DataFrame(results_list)

    return results_df, events_df


def test_session_differences(events_df):
    """
    Test whether regular trading hours tweets have different effects
    than after-hours tweets (including premarket, afterhours, overnight).
    """

    print("\n" + "=" * 70)
    print("COMPARISON: REGULAR HOURS vs NON-REGULAR HOURS")
    print("=" * 70)

    events_df = events_df.copy()

    # Create binary indicator: regular vs all other
    events_df['is_regular_hours'] = events_df['trading_session'] == 'regular'

    regular = events_df[events_df['is_regular_hours']]
    non_regular = events_df[~events_df['is_regular_hours']]

    print(f"\nRegular hours tweets: {len(regular)}")
    print(f"Non-regular hours tweets: {len(non_regular)}")

    windows = ['ret_5m', 'ret_15m', 'ret_30m', 'ret_60m']
    comparison_results = []

    print("\n### Two-Sample T-Tests (Regular vs Non-Regular Hours)")
    print("-" * 70)

    for window in windows:
        reg_data = regular[window].dropna()
        nonreg_data = non_regular[window].dropna()

        if len(reg_data) < 10 or len(nonreg_data) < 10:
            print(f"  {window}: insufficient data for comparison")
            continue

        # Two-sample t-test (Welch's, unequal variances)
        t_stat, p_value = stats.ttest_ind(reg_data, nonreg_data, equal_var=False)

        reg_mean = reg_data.mean()
        nonreg_mean = nonreg_data.mean()
        diff = reg_mean - nonreg_mean

        sig_stars = '***' if p_value < 0.01 else ('**' if p_value < 0.05 else ('*' if p_value < 0.10 else ''))

        comparison_results.append({
            'window': window.replace('ret_', '').replace('m', '_min'),
            'regular_mean': reg_mean,
            'regular_n': len(reg_data),
            'nonregular_mean': nonreg_mean,
            'nonregular_n': len(nonreg_data),
            'difference': diff,
            't_stat': t_stat,
            'p_value': p_value,
            'significant': p_value < 0.05
        })

        print(f"  {window:10s}: Regular={reg_mean:+.4f}% (n={len(reg_data)}) vs "
              f"Non-regular={nonreg_mean:+.4f}% (n={len(nonreg_data)})")
        print(f"              Difference={diff:+.4f}%, t={t_stat:.3f}, p={p_value:.4f} {sig_stars}")

    comparison_df = pd.DataFrame(comparison_results)

    return comparison_df


def test_trading_vs_nontrading_effects(events_df):
    """
    Additional analysis: Test if tweets posted during extended hours
    (premarket + afterhours) have effects that materialize at market open.
    """

    print("\n" + "=" * 70)
    print("EXTENDED HOURS ANALYSIS")
    print("=" * 70)

    # Group extended hours (premarket + afterhours)
    extended = events_df[events_df['trading_session'].isin(['premarket', 'afterhours'])]

    print(f"\nExtended hours tweets (premarket + afterhours): {len(extended)}")

    windows = ['ret_5m', 'ret_15m', 'ret_30m', 'ret_60m']

    print("\n### Returns for Extended Hours Tweets")
    print("(These returns are measured from the next/closest trading bar)")
    print("-" * 70)

    for window in windows:
        data = extended[window].dropna()
        if len(data) < 10:
            print(f"  {window}: insufficient data (n={len(data)})")
            continue

        mean = data.mean()
        std = data.std()
        t_stat, p_value = stats.ttest_1samp(data, 0)

        sig_stars = '***' if p_value < 0.01 else ('**' if p_value < 0.05 else ('*' if p_value < 0.10 else ''))

        print(f"  {window:10s}: mean={mean:+.4f}%, std={std:.4f}%, n={len(data)}, "
              f"t={t_stat:+.3f}, p={p_value:.4f} {sig_stars}")


def create_summary_table(results_df, comparison_df):
    """Create a LaTeX-ready summary table for the paper."""

    print("\n" + "=" * 70)
    print("SUMMARY TABLE FOR PAPER")
    print("=" * 70)

    # Pivot for display
    pivot = results_df.pivot(index='trading_session', columns='window', values='mean_return_pct')

    print("\n### Mean Returns (%) by Trading Session and Window")
    print("-" * 50)

    # Reorder rows
    order = ['regular', 'premarket', 'afterhours', 'overnight_weekend']
    pivot = pivot.reindex([s for s in order if s in pivot.index])

    print(pivot.round(4).to_string())

    # Add N counts
    print("\n### Sample Sizes by Trading Session")
    print("-" * 50)

    n_pivot = results_df.pivot(index='trading_session', columns='window', values='n_valid')
    n_pivot = n_pivot.reindex([s for s in order if s in n_pivot.index])
    print(n_pivot.to_string())


def main():
    """Main entry point."""

    print("=" * 70)
    print("TRADING HOURS ANALYSIS - REFEREE REVISION RESPONSE")
    print("Addressing concern: ~40% of tweets occur outside trading hours")
    print("=" * 70)

    # Load data
    coercive, events = load_data()

    # Analyze by trading session
    results_df, events_categorized = analyze_by_trading_hours(events)

    # Test differences between regular and non-regular hours
    comparison_df = test_session_differences(events_categorized)

    # Extended hours analysis
    test_trading_vs_nontrading_effects(events_categorized)

    # Summary table
    create_summary_table(results_df, comparison_df)

    # Save results
    output_path = RESULTS_DIR / 'event_study_by_trading_hours.csv'
    results_df.to_csv(output_path, index=False)
    print(f"\n\nSaved trading hours analysis to: {output_path}")

    # Save comparison results
    comparison_path = RESULTS_DIR / 'trading_hours_comparison.csv'
    comparison_df.to_csv(comparison_path, index=False)
    print(f"Saved comparison results to: {comparison_path}")

    # Save categorized events
    events_path = RESULTS_DIR / 'event_study_with_trading_sessions.csv'
    events_categorized.to_csv(events_path, index=False)
    print(f"Saved categorized events to: {events_path}")

    print("\n" + "=" * 70)
    print("TRADING HOURS ANALYSIS COMPLETE")
    print("=" * 70)

    return results_df, comparison_df


if __name__ == '__main__':
    results, comparison = main()
