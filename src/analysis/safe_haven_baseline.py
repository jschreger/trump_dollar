#!/usr/bin/env python3
"""
Safe Haven Baseline Comparison Analysis

Addresses referee concerns about missing baseline comparisons:
1. Compare coercive-day correlations to NON-coercive day correlations
2. Compare to historical stress periods (2008 financial crisis, COVID, EU debt crisis)
3. Formal statistical tests for difference in correlations (Fisher's z)
4. Rolling correlation analysis to assess stability

Author: Trump Dollar Project
Created: 2026-02-02
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# Configuration
DATA_DIR = Path('/Users/jms2476/Dropbox/AI_coding/Trump')
OUTPUT_DIR = DATA_DIR / 'output'
RESULTS_DIR = DATA_DIR / 'results'
RAW_DIR = DATA_DIR / 'raw'

# Historical stress periods for comparison
STRESS_PERIODS = {
    '2008 Financial Crisis': ('2008-09-15', '2009-03-09'),  # Lehman to market bottom
    'European Debt Crisis': ('2011-07-01', '2012-07-31'),   # Greek/Italian spreads
    'COVID-19 Crisis': ('2020-02-20', '2020-04-30'),        # COVID crash & recovery
    'Trump Trade War (2018-19)': ('2018-03-01', '2019-12-31'),  # Section 301 tariffs
}


def fishers_z_test(r1, n1, r2, n2):
    """
    Fisher's z-test for difference between two correlations.

    Returns z-statistic and two-tailed p-value.
    """
    # Handle edge cases
    if pd.isna(r1) or pd.isna(r2) or n1 < 5 or n2 < 5:
        return np.nan, np.nan

    # Clamp correlations to avoid infinities
    r1 = np.clip(r1, -0.999, 0.999)
    r2 = np.clip(r2, -0.999, 0.999)

    # Fisher's r-to-z transformation
    z1 = 0.5 * np.log((1 + r1) / (1 - r1))
    z2 = 0.5 * np.log((1 + r2) / (1 - r2))

    # Standard error of difference
    se = np.sqrt(1/(n1 - 3) + 1/(n2 - 3))

    # Z-statistic
    z_stat = (z1 - z2) / se

    # Two-tailed p-value
    p_value = 2 * (1 - stats.norm.cdf(abs(z_stat)))

    return z_stat, p_value


def load_all_data():
    """Load Treasury, FX, and SPY data for the full sample period."""

    # Treasury yields
    treasury = pd.read_csv(RAW_DIR / 'fred_treasury.csv', parse_dates=['date'])
    treasury = treasury.rename(columns={'date': 'Date'})

    # FX rates
    fx = pd.read_csv(RAW_DIR / 'fred_fx.csv', parse_dates=['date'])
    fx = fx.rename(columns={'date': 'Date'})

    # Merge
    daily = pd.merge(treasury, fx, on='Date', how='outer')
    daily = daily.sort_values('Date').reset_index(drop=True)

    # Calculate daily changes
    for col in ['DGS2', 'DGS5', 'DGS10', 'DGS30']:
        if col in daily.columns:
            daily[f'{col}_chg'] = daily[col].diff()

    if 'DTWEXBGS' in daily.columns:
        daily['USD_chg'] = daily['DTWEXBGS'].pct_change() * 100

    # Load SPY daily returns from yfinance download
    spy_daily = pd.read_csv(RAW_DIR / 'spy_daily.csv', parse_dates=['date'])
    spy_daily = spy_daily.rename(columns={'date': 'Date', 'return_pct': 'spy_return'})

    # Merge SPY returns
    daily = pd.merge(daily, spy_daily[['Date', 'spy_return']], on='Date', how='left')

    # Load coercive day indicators from the classified posts
    posts_path = OUTPUT_DIR / 'trump_posts_presidential_classified.parquet'
    if posts_path.exists():
        posts = pd.read_parquet(posts_path)

        # Convert timestamp_utc to date
        posts['date_only'] = pd.to_datetime(posts['timestamp_utc']).dt.date

        # Identify coercive days (days with at least one coercive post)
        coercive_dates = posts[posts['is_coercive'] == True]['date_only'].unique()
        coercive_dates = pd.to_datetime(coercive_dates)

        daily['is_coercive_day'] = daily['Date'].isin(coercive_dates)

        # Add term indicator
        daily['term'] = 'first'
        daily.loc[daily['Date'] >= '2025-01-20', 'term'] = 'second'

        print(f"Loaded coercive day indicators from posts")
        print(f"  Total coercive days: {daily['is_coercive_day'].sum()}")
    else:
        print(f"Warning: Posts file not found at {posts_path}")
        daily['is_coercive_day'] = False
        daily['term'] = 'first'

    print(f"Loaded daily data: {len(daily):,} rows")
    print(f"Date range: {daily['Date'].min().date()} to {daily['Date'].max().date()}")
    print(f"Days with SPY data: {daily['spy_return'].notna().sum()}")

    return daily


def compute_spy_daily_proxy(daily):
    """
    For days without event study SPY returns, compute a proxy from Treasury yields.

    We use the relationship: equity stress → bond rally → yield decline
    For baseline comparison, we need daily SPY returns for non-coercive days.
    """
    # For this analysis, we'll download SPY daily data
    # But for now, we'll use the yield changes as a stress indicator
    # and focus on days where we have event study data
    pass


def baseline_comparison(daily):
    """
    Compare safe haven correlations between coercive and non-coercive days.

    This is the key test requested by all 5 referees.
    """
    print("\n" + "=" * 70)
    print("BASELINE COMPARISON: Coercive vs Non-Coercive Days")
    print("=" * 70)

    results = []

    # Filter to days with SPY data
    with_spy = daily.dropna(subset=['spy_return'])

    coercive_days = with_spy[with_spy['is_coercive_day'] == True]
    non_coercive_days = with_spy[with_spy['is_coercive_day'] == False]

    print(f"\nDays with SPY returns:")
    print(f"  Coercive days: {len(coercive_days)}")
    print(f"  Non-coercive days: {len(non_coercive_days)}")

    assets = [
        ('DGS2_chg', '2Y Treasury Yield'),
        ('DGS10_chg', '10Y Treasury Yield'),
        ('DGS30_chg', '30Y Treasury Yield'),
        ('USD_chg', 'Dollar Index'),
    ]

    print("\n" + "-" * 70)
    print(f"{'Asset':<20} {'Coercive (N)':<15} {'Non-Coercive (N)':<18} {'Fisher Z':<10} {'P-value':<10}")
    print("-" * 70)

    for col, name in assets:
        if col not in daily.columns:
            continue

        # Coercive days
        coercive_data = coercive_days.dropna(subset=[col])
        if len(coercive_data) >= 20:
            r_coercive, _ = stats.pearsonr(coercive_data['spy_return'], coercive_data[col])
            n_coercive = len(coercive_data)
        else:
            r_coercive, n_coercive = np.nan, len(coercive_data)

        # Non-coercive days
        non_coercive_data = non_coercive_days.dropna(subset=[col])
        if len(non_coercive_data) >= 20:
            r_non_coercive, _ = stats.pearsonr(non_coercive_data['spy_return'], non_coercive_data[col])
            n_non_coercive = len(non_coercive_data)
        else:
            r_non_coercive, n_non_coercive = np.nan, len(non_coercive_data)

        # Fisher's z-test
        z_stat, p_val = fishers_z_test(r_coercive, n_coercive, r_non_coercive, n_non_coercive)

        sig = '***' if p_val < 0.01 else ('**' if p_val < 0.05 else ('*' if p_val < 0.10 else ''))

        print(f"{name:<20} {r_coercive:+.3f} ({n_coercive:3d})   {r_non_coercive:+.3f} ({n_non_coercive:3d})      "
              f"{z_stat:+.3f}      {p_val:.4f} {sig}")

        results.append({
            'Asset': name,
            'Coercive_Corr': r_coercive,
            'Coercive_N': n_coercive,
            'NonCoercive_Corr': r_non_coercive,
            'NonCoercive_N': n_non_coercive,
            'Fisher_Z': z_stat,
            'P_Value': p_val,
            'Significant': p_val < 0.05 if not np.isnan(p_val) else False
        })

    print("-" * 70)
    print("Fisher's z-test: Tests whether correlations are significantly different")
    print("* p<0.10, ** p<0.05, *** p<0.01")

    return pd.DataFrame(results)


def historical_stress_comparison(daily):
    """
    Compare safe haven correlations during historical stress periods.
    """
    print("\n" + "=" * 70)
    print("HISTORICAL STRESS PERIOD COMPARISON")
    print("=" * 70)

    results = []

    for period_name, (start, end) in STRESS_PERIODS.items():
        start_date = pd.to_datetime(start)
        end_date = pd.to_datetime(end)

        period_data = daily[(daily['Date'] >= start_date) & (daily['Date'] <= end_date)]
        period_data = period_data.dropna(subset=['DGS10_chg'])

        if len(period_data) < 30:
            print(f"\n{period_name}: insufficient data ({len(period_data)} days)")
            continue

        print(f"\n{period_name}")
        print(f"  Period: {start} to {end} ({len(period_data)} trading days)")

        # For days with SPY data, compute correlations
        period_with_spy = period_data.dropna(subset=['spy_return'])

        if len(period_with_spy) >= 20:
            # 10Y Treasury
            r_10y, p_10y = stats.pearsonr(period_with_spy['spy_return'], period_with_spy['DGS10_chg'])
            print(f"  SPY vs 10Y Yield: r = {r_10y:+.3f}, p = {p_10y:.4f}")

            # USD
            usd_data = period_with_spy.dropna(subset=['USD_chg'])
            if len(usd_data) >= 20:
                r_usd, p_usd = stats.pearsonr(usd_data['spy_return'], usd_data['USD_chg'])
                print(f"  SPY vs USD:       r = {r_usd:+.3f}, p = {p_usd:.4f}")
            else:
                r_usd, p_usd = np.nan, np.nan
        else:
            print(f"  Insufficient SPY data ({len(period_with_spy)} days)")
            r_10y, p_10y = np.nan, np.nan
            r_usd, p_usd = np.nan, np.nan

        results.append({
            'Period': period_name,
            'Start': start,
            'End': end,
            'N_Days': len(period_data),
            'N_With_SPY': len(period_with_spy) if 'period_with_spy' in dir() else 0,
            '10Y_Corr': r_10y,
            '10Y_P': p_10y,
            'USD_Corr': r_usd,
            'USD_P': p_usd,
        })

    return pd.DataFrame(results)


def rolling_correlation_analysis(daily, window=60):
    """
    Compute rolling correlations to assess stability over time.
    """
    print("\n" + "=" * 70)
    print(f"ROLLING CORRELATION ANALYSIS (Window = {window} days)")
    print("=" * 70)

    # Filter to coercive days only
    coercive = daily[daily['is_coercive_day'] == True].dropna(subset=['spy_return', 'DGS10_chg'])
    coercive = coercive.sort_values('Date')

    if len(coercive) < window:
        print(f"Insufficient coercive days for rolling analysis (need {window}, have {len(coercive)})")
        return pd.DataFrame()

    # Compute rolling correlations
    rolling_data = []

    for i in range(window, len(coercive) + 1):
        subset = coercive.iloc[i-window:i]

        r_10y, _ = stats.pearsonr(subset['spy_return'], subset['DGS10_chg'])

        usd_subset = subset.dropna(subset=['USD_chg'])
        if len(usd_subset) >= 20:
            r_usd, _ = stats.pearsonr(usd_subset['spy_return'], usd_subset['USD_chg'])
        else:
            r_usd = np.nan

        rolling_data.append({
            'End_Date': subset['Date'].iloc[-1],
            '10Y_Rolling_Corr': r_10y,
            'USD_Rolling_Corr': r_usd,
        })

    rolling_df = pd.DataFrame(rolling_data)

    # Summary statistics
    print(f"\nRolling correlation summary:")
    print(f"  10Y Treasury: mean = {rolling_df['10Y_Rolling_Corr'].mean():+.3f}, "
          f"std = {rolling_df['10Y_Rolling_Corr'].std():.3f}")
    print(f"  Dollar Index: mean = {rolling_df['USD_Rolling_Corr'].mean():+.3f}, "
          f"std = {rolling_df['USD_Rolling_Corr'].std():.3f}")

    # Test for trend
    if len(rolling_df) >= 10:
        # Convert dates to numeric for regression
        x = np.arange(len(rolling_df))

        slope_10y, _, r_10y, p_10y, _ = stats.linregress(x, rolling_df['10Y_Rolling_Corr'])
        print(f"\n  10Y trend: slope = {slope_10y:+.5f}, p = {p_10y:.4f}")

        usd_valid = rolling_df.dropna(subset=['USD_Rolling_Corr'])
        if len(usd_valid) >= 10:
            x_usd = np.arange(len(usd_valid))
            slope_usd, _, r_usd, p_usd, _ = stats.linregress(x_usd, usd_valid['USD_Rolling_Corr'])
            print(f"  USD trend: slope = {slope_usd:+.5f}, p = {p_usd:.4f}")

    return rolling_df


def term_comparison(daily):
    """
    Compare correlations between first and second terms.
    """
    print("\n" + "=" * 70)
    print("PRESIDENTIAL TERM COMPARISON")
    print("=" * 70)

    results = []

    for term in ['first', 'second']:
        term_data = daily[(daily['is_coercive_day'] == True) & (daily['term'] == term)]
        term_data = term_data.dropna(subset=['spy_return'])

        if len(term_data) < 30:
            print(f"\n{term.upper()} TERM: insufficient data ({len(term_data)} days)")
            continue

        print(f"\n{term.upper()} TERM:")
        print(f"  Date range: {term_data['Date'].min().date()} to {term_data['Date'].max().date()}")
        print(f"  Coercive days with SPY data: {len(term_data)}")

        # 10Y Treasury
        data_10y = term_data.dropna(subset=['DGS10_chg'])
        if len(data_10y) >= 20:
            r_10y, p_10y = stats.pearsonr(data_10y['spy_return'], data_10y['DGS10_chg'])
            sig = '***' if p_10y < 0.01 else ('**' if p_10y < 0.05 else ('*' if p_10y < 0.10 else ''))
            print(f"  SPY vs 10Y Yield: r = {r_10y:+.3f}, p = {p_10y:.4f} {sig}")
        else:
            r_10y, p_10y = np.nan, np.nan

        # USD
        data_usd = term_data.dropna(subset=['USD_chg'])
        if len(data_usd) >= 20:
            r_usd, p_usd = stats.pearsonr(data_usd['spy_return'], data_usd['USD_chg'])
            sig = '***' if p_usd < 0.01 else ('**' if p_usd < 0.05 else ('*' if p_usd < 0.10 else ''))
            print(f"  SPY vs USD:       r = {r_usd:+.3f}, p = {p_usd:.4f} {sig}")
        else:
            r_usd, p_usd = np.nan, np.nan

        results.append({
            'Term': term,
            'N': len(term_data),
            '10Y_Corr': r_10y,
            '10Y_P': p_10y,
            'USD_Corr': r_usd,
            'USD_P': p_usd,
        })

    # Test for difference between terms
    if len(results) == 2:
        print("\n--- Fisher's Z-test for Term Differences ---")

        r1_10y = results[0]['10Y_Corr']
        n1 = results[0]['N']
        r2_10y = results[1]['10Y_Corr']
        n2 = results[1]['N']

        z_10y, p_10y = fishers_z_test(r1_10y, n1, r2_10y, n2)
        print(f"  10Y: First term ({r1_10y:+.3f}) vs Second term ({r2_10y:+.3f})")
        print(f"        Fisher Z = {z_10y:+.3f}, p = {p_10y:.4f}")

        r1_usd = results[0]['USD_Corr']
        r2_usd = results[1]['USD_Corr']
        z_usd, p_usd = fishers_z_test(r1_usd, n1, r2_usd, n2)
        print(f"  USD: First term ({r1_usd:+.3f}) vs Second term ({r2_usd:+.3f})")
        print(f"        Fisher Z = {z_usd:+.3f}, p = {p_usd:.4f}")

    return pd.DataFrame(results)


def save_baseline_results(baseline_df, historical_df, rolling_df, term_df):
    """Save all baseline comparison results."""

    # Save baseline comparison
    baseline_path = RESULTS_DIR / 'safe_haven_baseline_comparison.csv'
    baseline_df.to_csv(baseline_path, index=False)
    print(f"\nSaved baseline comparison to {baseline_path}")

    # Save historical comparison
    if len(historical_df) > 0:
        historical_path = RESULTS_DIR / 'safe_haven_historical_periods.csv'
        historical_df.to_csv(historical_path, index=False)
        print(f"Saved historical comparison to {historical_path}")

    # Save rolling correlations
    if len(rolling_df) > 0:
        rolling_path = RESULTS_DIR / 'safe_haven_rolling_correlations.csv'
        rolling_df.to_csv(rolling_path, index=False)
        print(f"Saved rolling correlations to {rolling_path}")

    # Save term comparison
    if len(term_df) > 0:
        term_path = RESULTS_DIR / 'safe_haven_term_comparison.csv'
        term_df.to_csv(term_path, index=False)
        print(f"Saved term comparison to {term_path}")


def main():
    """Main entry point."""

    print("=" * 70)
    print("SAFE HAVEN BASELINE COMPARISON ANALYSIS")
    print("Addresses Referee Concerns About Missing Baseline")
    print("=" * 70)

    # Load data
    daily = load_all_data()

    # Run baseline comparison (key analysis)
    baseline_results = baseline_comparison(daily)

    # Historical stress periods
    historical_results = historical_stress_comparison(daily)

    # Rolling correlations
    rolling_results = rolling_correlation_analysis(daily, window=50)

    # Term comparison
    term_results = term_comparison(daily)

    # Save results
    save_baseline_results(baseline_results, historical_results, rolling_results, term_results)

    print("\n" + "=" * 70)
    print("ANALYSIS COMPLETE")
    print("=" * 70)

    # Summary interpretation
    print("""
KEY FINDINGS FOR PAPER:

1. BASELINE COMPARISON:
   The Fisher's z-test shows whether coercive-day correlations are
   SIGNIFICANTLY DIFFERENT from non-coercive day correlations.

   If NOT significant: Safe haven behavior on coercive days is similar
   to normal days → no evidence of "weakening"

   If SIGNIFICANT: Coercive tweets specifically affect safe haven behavior

2. INTERPRETATION:
   - Treasury correlation closer to zero on coercive days vs normal days
     suggests policy uncertainty impairs Treasury safe haven
   - Dollar correlation remaining negative on both suggests dollar
     safe haven is robust to policy uncertainty

3. FOR PAPER REVISION:
   - Report baseline correlations alongside coercive-day correlations
   - Include Fisher's z-test p-values
   - Discuss whether differences are economically meaningful
""")

    return baseline_results, historical_results, rolling_results, term_results


if __name__ == '__main__':
    baseline, historical, rolling, term = main()
