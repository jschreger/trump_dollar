#!/usr/bin/env python3
"""
Major Events Analysis: Identifying and Validating Market-Moving Coercive Tweets

This script analyzes the biggest market-moving events from coercive Trump tweets,
using instantaneous price and volume reactions to identify genuine market impact.

Author: Trump Dollar Project
Created: 2026-02-01
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
import pytz
import warnings
warnings.filterwarnings('ignore')

# Configuration
DATA_DIR = Path('/Users/jms2476/Dropbox/AI_coding/Trump')
OUTPUT_DIR = DATA_DIR / 'output'
RESULTS_DIR = DATA_DIR / 'results'
RAW_DIR = DATA_DIR / 'raw'
FIG_DIR = Path('/Users/jms2476/Dropbox/Apps/Overleaf/trump_dollar/figures')

ET = pytz.timezone('America/New_York')
UTC = pytz.UTC


def load_data():
    """Load all required data."""
    print("Loading data...")

    # Coercive posts
    posts = pd.read_parquet(OUTPUT_DIR / 'trump_posts_presidential_classified.parquet')
    posts = posts[posts['is_coercive'] == True].copy()
    posts['timestamp_utc'] = pd.to_datetime(posts['timestamp_utc'])
    print(f"  Coercive posts: {len(posts):,}")

    # SPY minute data
    spy = pd.read_parquet(RAW_DIR / 'spy_minute_coercive_days.parquet')
    spy['timestamp'] = pd.to_datetime(spy['timestamp'])
    spy['date_parsed'] = pd.to_datetime(spy['date']).dt.date
    print(f"  SPY bars: {len(spy):,}")

    # News links
    news = pd.read_csv(RESULTS_DIR / 'news_tweet_linked_v2.csv')
    print(f"  News links: {len(news):,}")

    return posts, spy, news


def calculate_instant_reaction(spy_df, tweet_ts, date):
    """Calculate instant (1-minute) price and volume reaction to a tweet.

    Returns:
        dict with ret_1m, vol_ratio, price_before, price_after, vol_normal, vol_at_tweet
    """
    # Filter to same date
    day_spy = spy_df[spy_df['date_parsed'] == date].sort_values('timestamp')
    if len(day_spy) == 0:
        return None

    # Convert tweet timestamp to naive for comparison
    if tweet_ts.tzinfo is not None:
        tweet_ts_naive = tweet_ts.replace(tzinfo=None)
    else:
        tweet_ts_naive = tweet_ts

    # Find bar closest to tweet time
    day_spy['time_diff'] = abs((day_spy['timestamp'] - tweet_ts_naive).dt.total_seconds())
    tweet_idx = day_spy['time_diff'].idxmin()
    tweet_bar = day_spy.loc[tweet_idx]

    # Only consider if within 2 minutes of tweet time
    if tweet_bar['time_diff'] > 120:
        return None

    # Get bar before tweet
    prev_bars = day_spy[day_spy['timestamp'] < tweet_bar['timestamp']]
    if len(prev_bars) == 0:
        return None
    prev_bar = prev_bars.iloc[-1]

    # Calculate 1-minute return
    ret_1m = (tweet_bar['close'] - prev_bar['close']) / prev_bar['close'] * 100

    # Calculate volume ratio (current bar vs average of prior 30 bars)
    lookback = 30
    prior_start_idx = max(0, len(prev_bars) - lookback)
    prior_bars = prev_bars.iloc[prior_start_idx:]
    avg_vol = prior_bars['volume'].mean()
    vol_ratio = tweet_bar['volume'] / avg_vol if avg_vol > 0 else 0

    # Also get 5-minute and 15-minute returns
    ret_5m = np.nan
    ret_15m = np.nan

    later_bars = day_spy[day_spy['timestamp'] > tweet_bar['timestamp']]

    # 5-minute return
    target_5m = tweet_bar['timestamp'] + timedelta(minutes=5)
    bars_5m = later_bars[abs((later_bars['timestamp'] - target_5m).dt.total_seconds()) <= 60]
    if len(bars_5m) > 0:
        ret_5m = (bars_5m.iloc[0]['close'] - tweet_bar['close']) / tweet_bar['close'] * 100

    # 15-minute return
    target_15m = tweet_bar['timestamp'] + timedelta(minutes=15)
    bars_15m = later_bars[abs((later_bars['timestamp'] - target_15m).dt.total_seconds()) <= 60]
    if len(bars_15m) > 0:
        ret_15m = (bars_15m.iloc[0]['close'] - tweet_bar['close']) / tweet_bar['close'] * 100

    return {
        'ret_1m': ret_1m,
        'ret_5m': ret_5m,
        'ret_15m': ret_15m,
        'vol_ratio': vol_ratio,
        'price_before': prev_bar['close'],
        'price_at_tweet': tweet_bar['close'],
        'vol_normal': avg_vol,
        'vol_at_tweet': tweet_bar['volume'],
        'tweet_timestamp': tweet_bar['timestamp'],
    }


def analyze_major_events(posts, spy, news):
    """Analyze all coercive tweets and identify major market-moving events."""

    print("\n" + "=" * 60)
    print("ANALYZING MAJOR MARKET EVENTS")
    print("=" * 60)

    results = []

    for idx, post in posts.iterrows():
        ts = post['timestamp_utc']
        ts_et = ts.tz_localize(UTC).astimezone(ET) if ts.tzinfo is None else ts.astimezone(ET)
        date = ts_et.date()

        # Calculate instant reaction
        reaction = calculate_instant_reaction(spy, ts, date)
        if reaction is None:
            continue

        result = {
            'date': date,
            'timestamp_utc': ts,
            'timestamp_et': ts_et,
            'text': str(post['text'])[:150],
            **reaction
        }
        results.append(result)

    df = pd.DataFrame(results)
    print(f"Analyzed {len(df):,} events with market data")

    return df


def identify_outliers(events_df, threshold_ret=0.5, threshold_vol=3.0):
    """Identify major events based on return and volume outliers.

    Args:
        events_df: DataFrame with event data
        threshold_ret: Absolute 1-min return threshold (%)
        threshold_vol: Volume ratio threshold (x normal)

    Returns:
        DataFrame of major events
    """
    # Filter to events with significant price moves OR volume spikes
    major = events_df[
        (abs(events_df['ret_1m']) > threshold_ret) |
        (events_df['vol_ratio'] > threshold_vol)
    ].copy()

    # Sort by absolute return
    major['abs_ret_1m'] = abs(major['ret_1m'])
    major = major.sort_values('abs_ret_1m', ascending=False)

    return major


def validate_against_news(major_events, news_df):
    """Cross-reference major events with news coverage."""

    if len(news_df) == 0:
        return major_events

    news_df['date'] = pd.to_datetime(news_df['event_date']).dt.date

    major_events['has_news'] = major_events['date'].isin(news_df['date'].values)

    # Add headline if available
    def get_headline(row):
        matches = news_df[news_df['date'] == row['date']]
        if len(matches) > 0:
            return matches.iloc[0].get('headline', '')
        return ''

    major_events['news_headline'] = major_events.apply(get_headline, axis=1)

    return major_events


def print_major_events(major_events, top_n=20):
    """Print summary of major market-moving events."""

    print("\n" + "=" * 60)
    print(f"TOP {top_n} MARKET-MOVING EVENTS")
    print("=" * 60)

    for i, (_, row) in enumerate(major_events.head(top_n).iterrows()):
        print(f"\n{i+1}. {row['date']} ({row['timestamp_et'].strftime('%H:%M ET')})")
        print(f"   1-min Return: {row['ret_1m']:+.3f}%")
        print(f"   Volume Ratio: {row['vol_ratio']:.1f}x normal")
        print(f"   Price: ${row['price_before']:.2f} -> ${row['price_at_tweet']:.2f}")
        if row.get('has_news'):
            headline = row.get('news_headline', 'Yes')
            if pd.notna(headline) and headline:
                print(f"   NEWS: {str(headline)[:60]}")
        print(f"   Tweet: {row['text'][:80]}...")


def save_results(events_df, major_events):
    """Save analysis results."""

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Save all events
    events_path = RESULTS_DIR / 'major_events_analysis.csv'
    events_df.to_csv(events_path, index=False)

    # Save major events
    major_path = RESULTS_DIR / 'major_market_movers.csv'
    major_events.to_csv(major_path, index=False)

    # Save summary for paper
    summary_path = FIG_DIR / 'major_events_summary.txt'
    with open(summary_path, 'w') as f:
        f.write("MAJOR MARKET-MOVING COERCIVE TWEETS\n")
        f.write("=" * 50 + "\n\n")

        for i, (_, row) in enumerate(major_events.head(10).iterrows()):
            f.write(f"{i+1}. {row['date']}\n")
            f.write(f"   Time: {row['timestamp_et'].strftime('%H:%M ET')}\n")
            f.write(f"   1-min Return: {row['ret_1m']:+.3f}%\n")
            f.write(f"   Volume Spike: {row['vol_ratio']:.1f}x normal\n")
            f.write(f"   Tweet: {row['text'][:100]}...\n\n")

    print(f"\nResults saved to: {RESULTS_DIR}")
    print(f"Summary saved to: {summary_path}")


def main():
    """Main entry point."""

    print("=" * 60)
    print("MAJOR EVENTS ANALYSIS")
    print("=" * 60)

    # Load data
    posts, spy, news = load_data()

    # Analyze all events
    events_df = analyze_major_events(posts, spy, news)

    # Identify major events
    major_events = identify_outliers(events_df, threshold_ret=0.3, threshold_vol=3.0)

    # Validate against news
    major_events = validate_against_news(major_events, news)

    # Print summary
    print_major_events(major_events)

    # Save results
    save_results(events_df, major_events)

    # Summary statistics
    print("\n" + "=" * 60)
    print("SUMMARY STATISTICS")
    print("=" * 60)

    print(f"\nTotal events analyzed: {len(events_df):,}")
    print(f"Major events identified: {len(major_events):,}")
    print(f"Events with news coverage: {major_events['has_news'].sum()}")

    print(f"\n1-minute return statistics:")
    print(f"  Mean: {events_df['ret_1m'].mean():.4f}%")
    print(f"  Std:  {events_df['ret_1m'].std():.4f}%")
    print(f"  Min:  {events_df['ret_1m'].min():.4f}%")
    print(f"  Max:  {events_df['ret_1m'].max():.4f}%")

    print(f"\nVolume ratio statistics:")
    print(f"  Mean: {events_df['vol_ratio'].mean():.2f}x")
    print(f"  Max:  {events_df['vol_ratio'].max():.2f}x")

    return events_df, major_events


if __name__ == '__main__':
    events, major = main()
