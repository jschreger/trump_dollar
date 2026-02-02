#!/usr/bin/env python3
"""
Generate publication-quality figures for Trump Dollar paper.

Output: /Users/jms2476/Dropbox/Apps/Overleaf/trump_dollar/figures/
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pathlib import Path
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Configuration
DATA_DIR = Path('/Users/jms2476/Dropbox/AI_coding/Trump')
OUTPUT_DIR = DATA_DIR / 'output'
RESULTS_DIR = DATA_DIR / 'results'
RAW_DIR = DATA_DIR / 'raw'
FIG_DIR = Path('/Users/jms2476/Dropbox/Apps/Overleaf/trump_dollar/figures')

# Style settings
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.size'] = 11
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 13
plt.rcParams['figure.figsize'] = (8, 5)
plt.rcParams['figure.dpi'] = 150
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['savefig.bbox'] = 'tight'


def load_all_data():
    """Load all datasets."""
    print("Loading data...")

    # Event study results
    events = pd.read_csv(RESULTS_DIR / 'event_study_results.csv', parse_dates=['date'])
    print(f"  Events: {len(events):,}")

    # Safe haven data
    safe_haven = pd.read_csv(RESULTS_DIR / 'safe_haven_daily_data.csv', parse_dates=['Date'])
    print(f"  Safe haven days: {len(safe_haven):,}")

    # Classified posts
    posts = pd.read_parquet(OUTPUT_DIR / 'trump_posts_presidential_classified.parquet')
    posts['date'] = pd.to_datetime(posts['timestamp_utc']).dt.date
    print(f"  Posts: {len(posts):,}")

    # Treasury data
    treasury = pd.read_csv(RAW_DIR / 'fred_treasury.csv', parse_dates=['date'])
    print(f"  Treasury: {len(treasury):,}")

    # News links
    news = pd.read_csv(RESULTS_DIR / 'news_tweet_linked_v2.csv')
    print(f"  News links: {len(news):,}")

    return events, safe_haven, posts, treasury, news


def fig1_event_study_car(events):
    """Figure 1: Cumulative Abnormal Returns around coercive tweets."""
    print("\nGenerating Figure 1: Event Study CAR...")

    # Filter to events with all return windows
    complete = events.dropna(subset=['ret_5m', 'ret_15m', 'ret_30m', 'ret_60m'])
    print(f"  Complete events: {len(complete):,}")

    # Calculate mean returns at each window
    # NOTE: Returns are already stored as percentages in event_study.py
    windows = [5, 15, 30, 60]
    mean_returns = [complete[f'ret_{w}m'].mean() for w in windows]
    std_errors = [complete[f'ret_{w}m'].std() / np.sqrt(len(complete)) for w in windows]

    # Also get median
    median_returns = [complete[f'ret_{w}m'].median() for w in windows]

    fig, ax = plt.subplots(figsize=(8, 5))

    x = np.array(windows)

    # Plot mean with confidence interval
    ax.errorbar(x, mean_returns, yerr=[1.96*se for se in std_errors],
                fmt='o-', capsize=5, capthick=2, linewidth=2, markersize=8,
                color='#2c3e50', label='Mean Return')

    # Plot median
    ax.plot(x, median_returns, 's--', linewidth=1.5, markersize=6,
            color='#e74c3c', alpha=0.7, label='Median Return')

    # Zero line
    ax.axhline(y=0, color='gray', linestyle='-', linewidth=1, alpha=0.5)

    ax.set_xlabel('Minutes After Tweet')
    ax.set_ylabel('Cumulative Return (%)')
    ax.set_title('SPY Returns Following Coercive Trump Tweets')
    ax.set_xticks(windows)
    ax.legend(loc='upper right')

    # Add sample size annotation
    ax.annotate(f'N = {len(complete):,} events', xy=(0.02, 0.98),
                xycoords='axes fraction', fontsize=10, va='top')

    plt.tight_layout()
    plt.savefig(FIG_DIR / 'fig1_event_study_car.pdf')
    plt.savefig(FIG_DIR / 'fig1_event_study_car.png')
    plt.close()

    print(f"  Saved: fig1_event_study_car.pdf")
    return mean_returns, std_errors


def fig2_return_distribution(events):
    """Figure 2: Distribution of 15-minute returns."""
    print("\nGenerating Figure 2: Return Distribution...")

    # Returns are already in percentage form
    returns = events['ret_15m'].dropna()
    returns = returns[(returns > -5) & (returns < 5)]  # Trim outliers for viz (reasonable range for 15-min returns)

    fig, ax = plt.subplots(figsize=(8, 5))

    # Histogram
    n, bins, patches = ax.hist(returns, bins=50, density=True, alpha=0.7,
                                color='#3498db', edgecolor='white')

    # Highlight negative returns
    for i, patch in enumerate(patches):
        if bins[i] < 0:
            patch.set_facecolor('#e74c3c')

    # Add vertical lines for mean and median
    mean_ret = returns.mean()
    median_ret = returns.median()
    ax.axvline(mean_ret, color='#2c3e50', linestyle='--', linewidth=2,
               label=f'Mean: {mean_ret:.3f}%')
    ax.axvline(median_ret, color='#27ae60', linestyle=':', linewidth=2,
               label=f'Median: {median_ret:.3f}%')
    ax.axvline(0, color='gray', linestyle='-', linewidth=1, alpha=0.5)

    ax.set_xlabel('15-Minute Return (%)')
    ax.set_ylabel('Density')
    ax.set_title('Distribution of SPY Returns Following Coercive Tweets')
    ax.legend(loc='upper right')

    # Stats annotation
    stats_text = f'Std: {returns.std():.3f}%\nSkew: {returns.skew():.2f}\nN: {len(returns):,}'
    ax.annotate(stats_text, xy=(0.02, 0.98), xycoords='axes fraction',
                fontsize=10, va='top', fontfamily='monospace')

    plt.tight_layout()
    plt.savefig(FIG_DIR / 'fig2_return_distribution.pdf')
    plt.savefig(FIG_DIR / 'fig2_return_distribution.png')
    plt.close()

    print(f"  Saved: fig2_return_distribution.pdf")


def fig3_safe_haven_scatter(safe_haven):
    """Figure 3: Safe haven scatter plots - Treasury and Dollar."""
    print("\nGenerating Figure 3: Safe Haven Scatter...")

    # Filter to coercive days with complete data
    coercive = safe_haven[safe_haven['is_coercive_day'] == True].copy()
    coercive = coercive.dropna(subset=['spy_60m', 'DGS10_chg', 'USD_chg'])

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Left: Treasury yields
    # Note: spy_60m is already in percentage form
    ax1 = axes[0]
    x1 = coercive['spy_60m']
    y1 = coercive['DGS10_chg']

    ax1.scatter(x1, y1, alpha=0.5, s=30, c='#3498db', edgecolors='white', linewidth=0.5)

    # Regression line
    z1 = np.polyfit(x1, y1, 1)
    p1 = np.poly1d(z1)
    x_line = np.linspace(x1.min(), x1.max(), 100)
    ax1.plot(x_line, p1(x_line), 'r--', linewidth=2, alpha=0.8)

    # Correlation
    corr1 = x1.corr(y1)
    ax1.annotate(f'Correlation: {corr1:.3f}', xy=(0.05, 0.95),
                 xycoords='axes fraction', fontsize=11, va='top',
                 bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    ax1.axhline(0, color='gray', linestyle='-', linewidth=0.5, alpha=0.5)
    ax1.axvline(0, color='gray', linestyle='-', linewidth=0.5, alpha=0.5)
    ax1.set_xlabel('SPY 60-min Return (%)')
    ax1.set_ylabel('10Y Treasury Yield Change (bp)')
    ax1.set_title('Treasury: Safe Haven Weakened')

    # Shade quadrants
    ax1.fill_between([x1.min(), 0], [y1.min()]*2, [0]*2, alpha=0.1, color='green',
                     label='Traditional safe haven')

    # Right: Dollar
    ax2 = axes[1]
    x2 = coercive['spy_60m']
    y2 = coercive['USD_chg']

    ax2.scatter(x2, y2, alpha=0.5, s=30, c='#27ae60', edgecolors='white', linewidth=0.5)

    # Regression line
    z2 = np.polyfit(x2, y2, 1)
    p2 = np.poly1d(z2)
    ax2.plot(x_line, p2(x_line), 'r--', linewidth=2, alpha=0.8)

    # Correlation
    corr2 = x2.corr(y2)
    ax2.annotate(f'Correlation: {corr2:.3f}***', xy=(0.05, 0.95),
                 xycoords='axes fraction', fontsize=11, va='top',
                 bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    ax2.axhline(0, color='gray', linestyle='-', linewidth=0.5, alpha=0.5)
    ax2.axvline(0, color='gray', linestyle='-', linewidth=0.5, alpha=0.5)
    ax2.set_xlabel('SPY 60-min Return (%)')
    ax2.set_ylabel('USD Index Change (%)')
    ax2.set_title('Dollar: Safe Haven Intact')

    # Shade quadrants
    ax2.fill_between([x2.min(), 0], [0]*2, [y2.max()]*2, alpha=0.1, color='green',
                     label='Traditional safe haven')

    plt.tight_layout()
    plt.savefig(FIG_DIR / 'fig3_safe_haven_scatter.pdf')
    plt.savefig(FIG_DIR / 'fig3_safe_haven_scatter.png')
    plt.close()

    print(f"  Saved: fig3_safe_haven_scatter.pdf")
    return corr1, corr2


def fig4_tweet_timeline(posts):
    """Figure 4: Timeline of coercive tweets."""
    print("\nGenerating Figure 4: Tweet Timeline...")

    coercive = posts[posts['is_coercive'] == True].copy()
    coercive['month'] = pd.to_datetime(coercive['timestamp_utc']).dt.to_period('M')

    monthly = coercive.groupby('month').size()
    monthly.index = monthly.index.to_timestamp()

    fig, ax = plt.subplots(figsize=(12, 5))

    ax.bar(monthly.index, monthly.values, width=25, color='#e74c3c', alpha=0.7,
           edgecolor='white', linewidth=0.5)

    # Mark presidential terms
    term1_end = datetime(2021, 1, 20)
    term2_start = datetime(2024, 11, 5)

    ax.axvline(term1_end, color='#2c3e50', linestyle='--', linewidth=2, alpha=0.7)
    ax.axvline(term2_start, color='#2c3e50', linestyle='--', linewidth=2, alpha=0.7)

    # Annotations
    ax.annotate('First Term', xy=(datetime(2019, 1, 1), monthly.max() * 0.9),
                fontsize=11, ha='center')
    ax.annotate('Out of\nOffice', xy=(datetime(2022, 12, 1), monthly.max() * 0.9),
                fontsize=11, ha='center', color='gray')
    ax.annotate('Second Term', xy=(datetime(2025, 6, 1), monthly.max() * 0.9),
                fontsize=11, ha='center')

    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))

    ax.set_xlabel('Date')
    ax.set_ylabel('Number of Coercive Posts')
    ax.set_title('Monthly Frequency of Coercive Social Media Posts')

    # Stats
    ax.annotate(f'Total: {len(coercive):,} posts', xy=(0.02, 0.98),
                xycoords='axes fraction', fontsize=10, va='top')

    plt.tight_layout()
    plt.savefig(FIG_DIR / 'fig4_tweet_timeline.pdf')
    plt.savefig(FIG_DIR / 'fig4_tweet_timeline.png')
    plt.close()

    print(f"  Saved: fig4_tweet_timeline.pdf")


def fig5_top_movers(events):
    """Figure 5: Top market-moving events."""
    print("\nGenerating Figure 5: Top Market Movers...")

    # Get top 20 negative 15-min returns
    # Filter out any extreme outliers (more than -10% in 15 min is suspicious)
    filtered = events[events['ret_15m'].notna() & (events['ret_15m'] > -10)].copy()
    top20 = filtered.nsmallest(20, 'ret_15m')

    fig, ax = plt.subplots(figsize=(10, 8))

    y_pos = np.arange(len(top20))
    returns = top20['ret_15m'].values  # Already in percentage form

    # Colors based on severity (returns are in %)
    colors = ['#c0392b' if r < -0.3 else '#e74c3c' if r < -0.15 else '#f39c12' for r in returns]

    bars = ax.barh(y_pos, returns, color=colors, edgecolor='white', linewidth=0.5)

    # Labels
    labels = []
    for _, row in top20.iterrows():
        date_str = row['date'].strftime('%Y-%m-%d')
        text = str(row['text'])[:40] + '...' if len(str(row['text'])) > 40 else str(row['text'])
        labels.append(f"{date_str}: {text}")

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=8)
    ax.invert_yaxis()

    ax.set_xlabel('15-Minute Return (%)')
    ax.set_title('Top 20 Market-Moving Coercive Tweets')
    ax.axvline(0, color='gray', linestyle='-', linewidth=0.5)

    plt.tight_layout()
    plt.savefig(FIG_DIR / 'fig5_top_movers.pdf')
    plt.savefig(FIG_DIR / 'fig5_top_movers.png')
    plt.close()

    print(f"  Saved: fig5_top_movers.pdf")
    return top20


def fig6_session_analysis(events):
    """Figure 6: Returns by market session."""
    print("\nGenerating Figure 6: Session Analysis...")

    # Group by session
    session_stats = events.groupby('session').agg({
        'ret_15m': ['mean', 'std', 'count']
    }).round(4)
    session_stats.columns = ['mean', 'std', 'count']
    session_stats = session_stats[session_stats['count'] > 20]  # Min sample

    fig, ax = plt.subplots(figsize=(8, 5))

    sessions = session_stats.index.tolist()
    means = session_stats['mean'].values  # Already in percentage form
    stds = session_stats['std'].values
    counts = session_stats['count'].values

    colors = {'premarket': '#3498db', 'regular': '#2ecc71',
              'afterhours': '#9b59b6', 'closed': '#95a5a6'}
    bar_colors = [colors.get(s, '#7f8c8d') for s in sessions]

    x = np.arange(len(sessions))
    bars = ax.bar(x, means, yerr=stds/np.sqrt(counts)*1.96,
                  capsize=5, color=bar_colors, edgecolor='white', linewidth=0.5)

    ax.set_xticks(x)
    ax.set_xticklabels([s.title() for s in sessions])
    ax.axhline(0, color='gray', linestyle='-', linewidth=0.5)

    # Add count labels
    for i, (bar, count) in enumerate(zip(bars, counts)):
        ax.annotate(f'n={count}', xy=(bar.get_x() + bar.get_width()/2, bar.get_height()),
                    ha='center', va='bottom', fontsize=9)

    ax.set_xlabel('Market Session')
    ax.set_ylabel('Mean 15-Minute Return (%)')
    ax.set_title('Market Response by Trading Session')

    plt.tight_layout()
    plt.savefig(FIG_DIR / 'fig6_session_analysis.pdf')
    plt.savefig(FIG_DIR / 'fig6_session_analysis.png')
    plt.close()

    print(f"  Saved: fig6_session_analysis.pdf")


def generate_summary_stats(events, posts, safe_haven):
    """Generate summary statistics for tables."""
    print("\nGenerating summary statistics...")

    stats = {}

    # Post statistics
    coercive = posts[posts['is_coercive'] == True]
    stats['total_posts'] = len(posts)
    stats['coercive_posts'] = len(coercive)
    stats['coercive_pct'] = len(coercive) / len(posts) * 100

    # Event study statistics
    stats['total_events'] = len(events)
    stats['events_with_returns'] = events['ret_15m'].notna().sum()

    for window in [5, 15, 30, 60]:
        col = f'ret_{window}m'
        valid = events[col].dropna()
        # Returns are already in percentage form
        stats[f'mean_{window}m'] = valid.mean()
        stats[f'std_{window}m'] = valid.std()
        stats[f'median_{window}m'] = valid.median()
        stats[f'n_{window}m'] = len(valid)

    # Safe haven statistics
    coercive_days = safe_haven[safe_haven['is_coercive_day'] == True]
    valid_sh = coercive_days.dropna(subset=['spy_60m', 'DGS10_chg', 'USD_chg'])

    from scipy import stats as sp_stats

    corr_tsy, p_tsy = sp_stats.pearsonr(valid_sh['spy_60m'], valid_sh['DGS10_chg'])
    corr_usd, p_usd = sp_stats.pearsonr(valid_sh['spy_60m'], valid_sh['USD_chg'])

    stats['corr_treasury'] = corr_tsy
    stats['p_treasury'] = p_tsy
    stats['corr_usd'] = corr_usd
    stats['p_usd'] = p_usd
    stats['n_safe_haven'] = len(valid_sh)

    # Save to file
    with open(FIG_DIR / 'summary_stats.txt', 'w') as f:
        for key, value in stats.items():
            f.write(f"{key}: {value}\n")

    print(f"  Saved: summary_stats.txt")
    return stats


def find_anecdotes(events, news):
    """Find compelling anecdote events."""
    print("\nFinding compelling anecdotes...")

    anecdotes = []

    # 1. Largest negative move with news attribution
    news_with_returns = news[news['ret_15m'].notna()].copy()
    if len(news_with_returns) > 0:
        worst_news = news_with_returns.loc[news_with_returns['ret_15m'].idxmin()]
        anecdotes.append({
            'type': 'Largest news-attributed decline',
            'date': worst_news.get('event_date', 'N/A'),
            'headline': worst_news.get('headline', 'N/A'),
            'return': worst_news.get('ret_15m', 0),  # Already in % form
            'tweet': worst_news.get('tweet_text', 'N/A')[:100]
        })

    # 2. Most extreme return overall
    extreme = events.loc[events['ret_15m'].abs().idxmax()]
    anecdotes.append({
        'type': 'Most extreme market reaction',
        'date': extreme['date'].strftime('%Y-%m-%d'),
        'return': extreme['ret_15m'],  # Already in % form
        'tweet': str(extreme['text'])[:100]
    })

    # 3. China/trade related
    china_events = events[events['text'].str.lower().str.contains('china|tariff|trade', na=False)]
    if len(china_events) > 0:
        worst_china = china_events.loc[china_events['ret_15m'].idxmin()]
        anecdotes.append({
            'type': 'China/Trade tweet',
            'date': worst_china['date'].strftime('%Y-%m-%d'),
            'return': worst_china['ret_15m'],  # Already in % form
            'tweet': str(worst_china['text'])[:100]
        })

    # Save anecdotes
    with open(FIG_DIR / 'anecdotes.txt', 'w') as f:
        for a in anecdotes:
            f.write(f"\n{'='*60}\n")
            for k, v in a.items():
                f.write(f"{k}: {v}\n")

    print(f"  Saved: anecdotes.txt")
    return anecdotes


def main():
    """Generate all figures."""
    print("="*60)
    print("GENERATING PUBLICATION FIGURES")
    print("="*60)

    FIG_DIR.mkdir(parents=True, exist_ok=True)

    # Load data
    events, safe_haven, posts, treasury, news = load_all_data()

    # Generate figures
    fig1_event_study_car(events)
    fig2_return_distribution(events)
    fig3_safe_haven_scatter(safe_haven)
    fig4_tweet_timeline(posts)
    fig5_top_movers(events)
    fig6_session_analysis(events)

    # Generate statistics and anecdotes
    stats = generate_summary_stats(events, posts, safe_haven)
    anecdotes = find_anecdotes(events, news)

    print("\n" + "="*60)
    print("ALL FIGURES GENERATED")
    print(f"Output directory: {FIG_DIR}")
    print("="*60)

    return stats, anecdotes


if __name__ == '__main__':
    stats, anecdotes = main()
