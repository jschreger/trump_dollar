#!/usr/bin/env python3
"""
Safe Haven Analysis: Treasury and Dollar Response to Coercive Tweets

This script tests whether US Treasuries and the dollar still function as
traditional safe haven assets during Trump coercive tweet events.

Research Question:
- Traditional safe haven: When equities fall, investors flee to Treasuries
  (yields fall) and USD (strengthens)
- Does this relationship hold during Trump coercion events?
- Or has policy uncertainty undermined the safe haven status?

Author: Trump Dollar Project
Created: 2026-02-01
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# Configuration
DATA_DIR = Path('/Users/jms2476/Dropbox/AI_coding/Trump')
OUTPUT_DIR = DATA_DIR / 'output'
RESULTS_DIR = DATA_DIR / 'results'
RAW_DIR = DATA_DIR / 'raw'


def load_data():
    """Load all required datasets."""

    # Treasury yields
    treasury = pd.read_csv(RAW_DIR / 'fred_treasury.csv', parse_dates=['date'])
    treasury = treasury.rename(columns={'date': 'Date'})
    print(f"Loaded Treasury yields: {len(treasury):,} rows")

    # FX rates
    fx = pd.read_csv(RAW_DIR / 'fred_fx.csv', parse_dates=['date'])
    fx = fx.rename(columns={'date': 'Date'})
    print(f"Loaded FX rates: {len(fx):,} rows")

    # Event study results
    events = pd.read_csv(RESULTS_DIR / 'event_study_results.csv', parse_dates=['date'])
    print(f"Loaded event study: {len(events):,} events")

    # Classified posts (to get all coercive dates)
    posts = pd.read_parquet(OUTPUT_DIR / 'trump_posts_presidential_classified.parquet')
    posts['date'] = pd.to_datetime(posts['timestamp_utc']).dt.date
    print(f"Loaded posts: {len(posts):,} total")

    return treasury, fx, events, posts


def prepare_daily_data(treasury, fx, events, posts):
    """Prepare daily dataset with all variables."""

    # Get unique coercive dates
    coercive_dates = set(posts[posts['is_coercive'] == True]['date'].unique())
    print(f"Unique coercive dates: {len(coercive_dates)}")

    # Merge treasury and FX
    daily = pd.merge(treasury, fx, on='Date', how='outer')

    # Calculate daily changes
    for col in ['DGS2', 'DGS5', 'DGS10', 'DGS30']:
        if col in daily.columns:
            daily[f'{col}_chg'] = daily[col].diff()

    # Dollar index change
    if 'DTWEXBGS' in daily.columns:
        daily['USD_chg'] = daily['DTWEXBGS'].pct_change() * 100

    # Mark coercive days
    daily['date_only'] = pd.to_datetime(daily['Date']).dt.date
    daily['is_coercive_day'] = daily['date_only'].isin(coercive_dates)

    # Aggregate SPY returns by date from events
    if 'ret_60m' in events.columns:
        daily_spy = events.groupby('date').agg({
            'ret_5m': 'mean',
            'ret_15m': 'mean',
            'ret_30m': 'mean',
            'ret_60m': 'mean'
        }).reset_index()
        daily_spy['date'] = pd.to_datetime(daily_spy['date']).dt.date
        daily_spy.columns = ['date_only', 'spy_5m', 'spy_15m', 'spy_30m', 'spy_60m']

        daily = pd.merge(daily, daily_spy, on='date_only', how='left')

    print(f"Daily dataset: {len(daily):,} rows")
    print(f"Coercive days in sample: {daily['is_coercive_day'].sum()}")

    return daily


def test_safe_haven_correlations(daily):
    """Test correlations between SPY returns and safe haven assets."""

    print("\n" + "=" * 60)
    print("SAFE HAVEN CORRELATION ANALYSIS")
    print("=" * 60)

    # Filter to days with data
    coercive = daily[daily['is_coercive_day'] == True].dropna(subset=['spy_60m', 'DGS10_chg'])
    all_days = daily.dropna(subset=['DGS10_chg'])

    print(f"\nCoercive days with complete data: {len(coercive)}")

    # Traditional safe haven test:
    # When SPY falls, yields should fall (negative correlation with SPY)
    # When SPY falls, USD should rise (negative correlation with SPY)

    print("\n### Correlations: SPY Return vs Asset Change")
    print("-" * 50)
    print("Traditional safe haven: negative correlation expected")
    print("(When stocks fall, yields fall / USD rises)")

    assets = [
        ('DGS2_chg', '2Y Treasury Yield'),
        ('DGS10_chg', '10Y Treasury Yield'),
        ('DGS30_chg', '30Y Treasury Yield'),
        ('USD_chg', 'Dollar Index'),
    ]

    results = []

    for col, name in assets:
        if col not in daily.columns:
            continue

        # Coercive days only
        coercive_data = daily[daily['is_coercive_day'] == True].dropna(subset=['spy_60m', col])
        if len(coercive_data) >= 20:
            corr_c, p_c = stats.pearsonr(coercive_data['spy_60m'], coercive_data[col])
        else:
            corr_c, p_c = np.nan, np.nan

        # All days with SPY data
        all_data = daily.dropna(subset=['spy_60m', col])
        if len(all_data) >= 20:
            corr_all, p_all = stats.pearsonr(all_data['spy_60m'], all_data[col])
        else:
            corr_all, p_all = np.nan, np.nan

        sig_c = '***' if p_c < 0.01 else ('**' if p_c < 0.05 else ('*' if p_c < 0.10 else ''))
        sig_all = '***' if p_all < 0.01 else ('**' if p_all < 0.05 else ('*' if p_all < 0.10 else ''))

        print(f"\n  {name}:")
        print(f"    Coercive days (n={len(coercive_data):3d}): corr={corr_c:+.3f}, p={p_c:.4f} {sig_c}")
        print(f"    All tweet days (n={len(all_data):3d}): corr={corr_all:+.3f}, p={p_all:.4f} {sig_all}")

        results.append({
            'Asset': name,
            'Coercive_N': len(coercive_data),
            'Coercive_Corr': corr_c,
            'Coercive_P': p_c,
            'All_N': len(all_data),
            'All_Corr': corr_all,
            'All_P': p_all,
        })

    return pd.DataFrame(results)


def test_conditional_behavior(daily):
    """Test safe haven behavior conditional on equity market stress."""

    print("\n" + "=" * 60)
    print("CONDITIONAL SAFE HAVEN ANALYSIS")
    print("=" * 60)
    print("Testing: When SPY falls, do yields fall (flight to safety)?")

    # Define equity stress: SPY down more than 0.1%
    daily['spy_stress'] = daily['spy_60m'] < -0.1

    coercive = daily[daily['is_coercive_day'] == True].copy()

    stress_days = coercive[coercive['spy_stress'] == True]
    calm_days = coercive[coercive['spy_stress'] == False]

    print(f"\nCoercive days with SPY stress (ret < -0.1%): {len(stress_days)}")
    print(f"Coercive days without stress: {len(calm_days)}")

    assets = [('DGS10_chg', '10Y Yield'), ('USD_chg', 'USD Index')]

    print("\n### Mean Asset Changes on Stress vs Calm Days")
    print("-" * 50)

    results = []
    for col, name in assets:
        if col not in daily.columns:
            continue

        stress_mean = stress_days[col].mean()
        calm_mean = calm_days[col].mean()
        stress_n = stress_days[col].dropna().count()
        calm_n = calm_days[col].dropna().count()

        # T-test for difference
        stress_data = stress_days[col].dropna()
        calm_data = calm_days[col].dropna()
        if len(stress_data) > 5 and len(calm_data) > 5:
            t_stat, p_val = stats.ttest_ind(stress_data, calm_data)
        else:
            t_stat, p_val = np.nan, np.nan

        sig = '***' if p_val < 0.01 else ('**' if p_val < 0.05 else ('*' if p_val < 0.10 else ''))

        print(f"\n  {name}:")
        print(f"    Stress days: mean={stress_mean:+.4f} (n={stress_n})")
        print(f"    Calm days:   mean={calm_mean:+.4f} (n={calm_n})")
        print(f"    Difference:  {stress_mean - calm_mean:+.4f}, t={t_stat:.2f}, p={p_val:.4f} {sig}")

        # Interpretation
        if col == 'DGS10_chg':
            if stress_mean < calm_mean:
                interp = "Safe haven WORKING (yields fall more on stress days)"
            else:
                interp = "Safe haven WEAKENED (yields don't fall on stress days)"
        else:  # USD
            if stress_mean > calm_mean:
                interp = "Safe haven WORKING (USD rises more on stress days)"
            else:
                interp = "Safe haven WEAKENED (USD doesn't rise on stress days)"

        print(f"    Interpretation: {interp}")

        results.append({
            'Asset': name,
            'Stress_Mean': stress_mean,
            'Calm_Mean': calm_mean,
            'Difference': stress_mean - calm_mean,
            'P_Value': p_val,
            'Interpretation': interp
        })

    return pd.DataFrame(results)


def analyze_by_term(daily):
    """Compare safe haven behavior across presidential terms."""

    print("\n" + "=" * 60)
    print("SAFE HAVEN BY PRESIDENTIAL TERM")
    print("=" * 60)

    daily['term'] = daily['Date'].apply(
        lambda d: 'first' if d < datetime(2021, 1, 20) else 'second'
    )

    coercive = daily[daily['is_coercive_day'] == True]

    for term in ['first', 'second']:
        subset = coercive[coercive['term'] == term].dropna(subset=['spy_60m', 'DGS10_chg'])
        if len(subset) < 20:
            print(f"\n{term.upper()} TERM: insufficient data (n={len(subset)})")
            continue

        date_range = f"{subset['Date'].min().date()} to {subset['Date'].max().date()}"
        print(f"\n{term.upper()} TERM ({date_range}, n={len(subset)}):")

        # Correlation
        corr, p = stats.pearsonr(subset['spy_60m'], subset['DGS10_chg'])
        sig = '***' if p < 0.01 else ('**' if p < 0.05 else ('*' if p < 0.10 else ''))
        print(f"  SPY vs 10Y Yield correlation: {corr:+.3f} (p={p:.4f}) {sig}")

        # USD
        subset_usd = coercive[(coercive['term'] == term)].dropna(subset=['spy_60m', 'USD_chg'])
        if len(subset_usd) >= 20:
            corr_usd, p_usd = stats.pearsonr(subset_usd['spy_60m'], subset_usd['USD_chg'])
            sig_usd = '***' if p_usd < 0.01 else ('**' if p_usd < 0.05 else ('*' if p_usd < 0.10 else ''))
            print(f"  SPY vs USD correlation: {corr_usd:+.3f} (p={p_usd:.4f}) {sig_usd}")


def generate_summary_table(corr_results, cond_results):
    """Generate summary table of findings."""

    print("\n" + "=" * 60)
    print("SUMMARY OF FINDINGS")
    print("=" * 60)

    print("""
KEY RESEARCH QUESTION:
Do US Treasuries and the dollar still function as safe haven assets
during Trump coercive tweet events?

METHODOLOGY:
- Event study: SPY returns around coercive tweets (minute-level)
- Safe haven test: Correlation between SPY returns and yield/USD changes
- Conditional analysis: Asset behavior on equity stress days

TRADITIONAL SAFE HAVEN BEHAVIOR:
- When equities fall, investors seek safety
- Treasury yields should FALL (prices rise)
- USD should RISE (flight to dollar)
- Expected correlations: SPY return POSITIVELY correlated with yield changes
  (both fall together), NEGATIVELY correlated with USD (USD rises when SPY falls)
""")

    print("\nFINDINGS:")
    print("-" * 50)

    for _, row in corr_results.iterrows():
        asset = row['Asset']
        corr = row['Coercive_Corr']
        p = row['Coercive_P']

        if 'Yield' in asset:
            if corr > 0:
                finding = "SAFE HAVEN WORKING - yields and equities move together"
            else:
                finding = "ANOMALY - yields rise when equities fall (risk-off doesn't help bonds)"
        else:  # USD
            if corr < 0:
                finding = "SAFE HAVEN WORKING - USD rises when equities fall"
            else:
                finding = "ANOMALY - USD falls with equities (no flight to dollar)"

        print(f"\n  {asset}:")
        print(f"    Correlation with SPY: {corr:+.3f} (p={p:.4f})")
        print(f"    {finding}")


def save_all_results(daily, corr_results, cond_results):
    """Save all analysis results."""

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Save daily data
    daily_path = RESULTS_DIR / 'safe_haven_daily_data.csv'
    daily.to_csv(daily_path, index=False)

    # Save correlation results
    corr_path = RESULTS_DIR / 'safe_haven_correlations.csv'
    corr_results.to_csv(corr_path, index=False)

    # Save conditional results
    cond_path = RESULTS_DIR / 'safe_haven_conditional.csv'
    cond_results.to_csv(cond_path, index=False)

    print(f"\nResults saved to {RESULTS_DIR}")


def main():
    """Main entry point."""

    print("=" * 60)
    print("SAFE HAVEN ANALYSIS")
    print("Trump Coercive Tweets & Traditional Safe Haven Assets")
    print("=" * 60)

    # Load data
    treasury, fx, events, posts = load_data()

    # Prepare daily dataset
    daily = prepare_daily_data(treasury, fx, events, posts)

    # Run analyses
    corr_results = test_safe_haven_correlations(daily)
    cond_results = test_conditional_behavior(daily)
    analyze_by_term(daily)

    # Generate summary
    generate_summary_table(corr_results, cond_results)

    # Save results
    save_all_results(daily, corr_results, cond_results)

    print("\n" + "=" * 60)
    print("SAFE HAVEN ANALYSIS COMPLETE")
    print("=" * 60)

    return daily, corr_results, cond_results


if __name__ == '__main__':
    daily, corr, cond = main()
