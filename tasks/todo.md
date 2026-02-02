# Trump Dollar Project - Task Tracker

## Potential Next Steps

Pick any of these to continue the project:

### 1. Fill News Coverage Gaps
- 20 top market-moving tweets still have no news attribution
- Key gaps:
  - 2025-04-08: -47.64% (tariff announcement)
  - 2026-01-14: -28.11% (Greenland tweet)
  - 2025-04-07: -22.19% (China retaliation)
- Could search Bloomberg, Reuters, or other news sources

### 2. Formal Write-Up
- Convert `ANALYSIS_SUMMARY.md` into paper-ready document
- Add literature review section
- Add methodology section with equations
- Format tables for academic publication

### 3. Visualizations
- Event study cumulative abnormal returns plot
- Safe haven correlation scatter plots
- Time series of coercive tweet frequency by month
- Heatmap of returns by market session

### 4. Robustness Checks
- Different return windows (2-min, 120-min)
- First term vs second term comparison
- Weekday vs weekend posting patterns
- Market session analysis (premarket vs regular hours)
- Bootstrap confidence intervals

### 5. Extended Analysis
- Sector-level impacts (XLF, XLK, XLE ETFs)
- VIX response to coercive tweets
- Cross-asset correlations (gold, Bitcoin, oil)
- International markets (EFA, EEM)

---

## Completed Tasks

### News-Tweet Linking (2026-02-01)
- [x] Initial Factiva RTF parsing (71 articles)
- [x] Fix data source (was using broken file)
- [x] Manual linking of 14 high-confidence events
- [x] Automated linking from Factiva articles
- [x] Cross-reference with top market-moving tweets
- [x] Final validation

**Results**: 35 unique linked events

### Safe Haven Analysis (2026-02-01)
- [x] Merge Treasury/FX data with event study results
- [x] Calculate correlations on coercive days
- [x] Compare first vs second term
- [x] Generate summary report

**Results**: Treasury safe haven weakened, dollar intact

### Event Study (2026-02-01)
- [x] Match tweets to SPY minute bars
- [x] Calculate returns at 5/15/30/60 min windows
- [x] Statistical significance tests
- [x] Session analysis (premarket/regular/afterhours)

**Results**: No significant aggregate effect (1,034 events)

### Classification (2026-01-31)
- [x] Test classifier on 100 posts
- [x] Run full classification (30,947 posts)
- [x] Identify 1,485 coercive posts (4.8%)

### Data Collection (2026-01-30)
- [x] Twitter archive (54,323 tweets)
- [x] Truth Social (31,240 posts)
- [x] FRED Treasury/FX data
- [x] WRDS SPY minute data (487,262 bars)
- [x] Factiva news articles (71 articles)
