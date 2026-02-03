## Academic Writing Style (Schreger Style)

When writing academic papers, follow these conventions:

### Prose Flow
- Write in continuous flowing prose. Avoid bullet points in body text.
- Paragraphs should be substantial (8-15 sentences) with ideas developing naturally.
- Use transitions between ideas rather than enumerated lists.
- Convert lists to integrated sentences: "Our analysis proceeds in three steps: first..., second..., and third..."

### Research Questions & Hypotheses
- NEVER use formal numbered hypotheses (H1, H2) or research questions (RQ1, RQ2).
- Weave research questions naturally into introductory prose.
- State findings directly without "Finding 1:", "Result 1:" labels.

### Voice & Tone
- Use first person plural throughout: "We find...", "We document...", "We show..."
- Active voice preferred over passive.

### Literature Integration
- Cite papers inline as part of flowing sentences.
- Good: "Building on the framework of Pastor and Veronesi (2012), we examine..."
- Bad: "Pastor and Veronesi (2012) find X. Baker et al. (2016) find Y." (staccato listing)

### Lists & Enumeration
- Tables are for data/statistics only, never for summarizing findings.
- If a list is absolutely necessary, keep it short and integrate into paragraph flow.
- Examples should be woven naturally: "For example, when the US government pressured ASML..."

### Statistical Reporting
- NEVER put p-values in the abstract. State findings qualitatively ("significant", "no effect").
- P-values should be rare in main text. Report them in tables, reference significance in prose.
- Good: "The correlation is statistically significant at conventional levels."
- Bad: "The correlation is -0.15 (p = 0.009)." in running text.

### Paper Structure
- NO table of contents in working papers.
- NO separate "Preview of Results" subsection - weave preview into introduction naturally.
- NO separate "Contribution" subsection - weave contributions into the introduction flow.
- Introduction should flow: motivation → questions → setting → results preview → literature → roadmap.

### Data Section
- Be very detailed on data collection and construction.
- Describe sources, cleaning procedures, sample selection criteria in depth.
- Include enough detail that another researcher could replicate the dataset.

### Results Section
- Write substantial prose around results, not just "Table X shows Y."
- Interpret magnitudes, discuss economic significance, compare to benchmarks.
- Each finding deserves multiple sentences of discussion.

### Figures & Tables
- Figure/table notes should be detailed enough to make them self-contained.
- Reader should understand the figure without reading the main text.
- Include: data source, sample period, variable definitions, methodology notes.
- Figure notes must be: footnote size, left-aligned, and single-spaced.

---

## Workflow Orchestration

### 1. Plan Mode Default
- Enter plan mode for ANY non-trivial task (3+ steps or architectural decisions)
- If something goes sideways, STOP and re-plan immediately - don't keep pushing
- Use plan mode for verification steps, not just building
- Write detailed specs upfront to reduce ambiguity

### 2. Subagent Strategy to keep main context window clean
- Offload research, exploration, and parallel analysis to subagents
- For complex problems, throw more compute at it via subagents
- One task per subagent for focused execution

### 3. Self-Improvement Loop
- After ANY correction from the user: update 'tasks/lessons.md' with the pattern
- Write rules for yourself that prevent the same mistake
- Ruthlessly iterate on these lessons until mistake rate drops
- Review lessons at session start for relevant project

### 4. Verification Before Done
- Never mark a task complete without proving it works
- Diff behavior between main and your changes when relevant
- Ask yourself: "Would a staff engineer approve this?"
- Run tests, check logs, demonstrate correctness

### 5. Demand Elegance (Balanced)
- For non-trivial changes: pause and ask "is there a more elegant way?"
- If a fix feels hacky: "Knowing everything I know now, implement the elegant solution"
- Skip this for simple, obvious fixes - don't over-engineer
- Challenge your own work before presenting it

### 6. Autonomous Bug Fixing
- When given a bug report: just fix it. Don't ask for hand-holding
- Point at logs, errors, failing tests -> then resolve them
- Zero context switching required from the user
- Go fix failing CI tests without being told how

## Task Management
1. **Plan First**: Write plan to 'tasks/todo.md' with checkable items
2. **Verify Plan**: Check in before starting implementation
3. **Track Progress**: Mark items complete as you go
4. **Explain Changes**: High-level summary at each step
5. **Document Results**: Add review to 'tasks/todo.md'
6. **Capture Lessons**: Update 'tasks/lessons.md' after corrections

## Core Principles
- **Simplicity First**: Make every change as simple as possible. Impact minimal code.
- **No Laziness**: Find root causes. No temporary fixes. Senior developer standards.
- **Minimal Impact**: Changes should only touch what's necessary. Avoid introducing bugs

---

# Trump Coercion & Safe Haven Assets Research

## Project Summary

This project analyzes whether Trump's coercive social media posts impact equity markets and whether US Treasuries and the dollar still function as traditional safe haven assets during these events.

**Key Findings:**
1. **No significant aggregate market effect** - Individual coercive tweets do not systematically move SPY
2. **Treasury safe haven WEAKENED** - Yields rise (not fall) when stocks decline during coercive events
3. **Dollar safe haven INTACT** - USD rises when stocks fall (corr = -0.151, p = 0.007)

## Directory Structure

**Code Repository**: `/Users/jms2476/github/trump_dollar`
**Data Directory**: `/Users/jms2476/Dropbox/AI_coding/Trump`

### Data Folders
- `raw/` - Raw downloaded data (tweets, market data, news articles)
- `temp/` - Temporary intermediate files (checkpoints)
- `output/` - Final processed datasets
- `results/` - Tables, figures, and analysis outputs

## Data Sources

### Trump Social Media Posts
| Source | Coverage | Count | Location |
|--------|----------|-------|----------|
| GitHub CompleteTrumpTweetsArchive | 2009-2021 | 54,323 tweets | `raw/twitter_archive.csv` |
| CNN Truth Social Archive | 2022-present | 31,240 posts | `raw/truth_social.json` |
| Merged Dataset | All periods | 85,563 posts | `output/all_trump_posts.parquet` |
| Presidential Classified | Nov 2016-present | 30,947 posts | `output/trump_posts_presidential_classified.parquet` |

### Market Data
| Source | Data | Frequency | Location |
|--------|------|-----------|----------|
| FRED | Treasury yields (DGS2, DGS5, DGS10, DGS30) | Daily | `raw/fred_treasury.csv` |
| FRED | Dollar index (DTWEXBGS) | Daily | `raw/fred_fx.csv` |
| WRDS TAQ | SPY minute bars (coercive dates only) | 1-minute | `raw/spy_minute_coercive_days.parquet` |

### News Articles
| Source | Count | Location |
|--------|-------|----------|
| Factiva (WSJ, FT, NYT) | 71 articles | `raw/factiva_parsed_v2.csv` |
| News-Tweet Links | 35 events | `results/news_tweet_linked_v2.csv` |

## Scripts

### Data Collection (`src/data_collection/`)
- `twitter_archive.py` - Download and parse GitHub Trump tweet archive
- `truth_social.py` - Fetch CNN Truth Social JSON archive
- `fred_data.py` - Download FRED Treasury and FX data
- `wrds_coercive_dates.py` - Query WRDS TAQ for SPY minute data on coercive dates
- `merge_posts.py` - Merge Twitter + Truth Social into unified schema
- `parse_factiva.py` - Parse Factiva RTF exports

### Classification (`src/classification/`)
- `classify_coercive.py` - Classify posts as coercive/not using GPT-4o-mini
- `classify_coercive_parallel.py` - Parallel version (10x faster)

### Analysis (`src/analysis/`)
- `event_study.py` - Event study of SPY returns around coercive tweets
- `safe_haven.py` - Test Treasury/dollar safe haven behavior
- `link_news_tweets.py` - Link news articles to specific tweet events

## Project Status

### Completed
- [x] Directory structure created
- [x] Twitter archive collected (54,323 tweets)
- [x] Truth Social data collected (31,240 posts)
- [x] FRED data collected (Treasury yields, FX rates)
- [x] Datasets merged (85,563 total posts)
- [x] Classification completed (30,947 posts → 1,485 coercive, 4.8%)
- [x] WRDS equity data collected (487,262 minute bars across 553 trading days)
- [x] Event study analysis completed
- [x] Safe haven analysis completed
- [x] News-tweet linking completed (35 validated events)

### Key Statistics
| Metric | Value |
|--------|-------|
| Total presidential posts | 30,947 |
| Coercive posts | 1,485 (4.8%) |
| Trading days with coercive posts | 553 |
| SPY minute bars | 487,262 |
| News-tweet linked events | 35 |

## Analysis Results

### Event Study Findings
- **No significant aggregate effect** of coercive tweets on SPY returns
- 1,034 events analyzed with minute-level data
- Mean returns across all windows essentially zero (p > 0.05)
- Individual tweets do not systematically move the market

### Safe Haven Analysis Findings
1. **Treasury Safe Haven WEAKENED**
   - Negative correlation: when SPY falls, Treasury yields RISE (not fall)
   - 2Y yield: corr = -0.111 (p = 0.055)
   - Suggests Treasuries not providing traditional safety during coercive events

2. **Dollar Safe Haven INTACT**
   - Negative correlation: when SPY falls, USD RISES
   - USD index: corr = -0.151 (p = 0.007***)
   - Stronger effect in second term (corr = -0.179, p = 0.031)

### News Validation
- 35 news articles linked to specific coercive tweet events
- 14 manually verified with direct attribution quotes
- Key events: "Trade Tweets Shatter Markets' Calm" (NYT), "Industrials Plunge 878 Points" (WSJ)

### Results Files
| File | Description |
|------|-------------|
| `results/ANALYSIS_SUMMARY.md` | Full analysis report |
| `results/event_study_results.csv` | Individual event returns (1,034 events) |
| `results/safe_haven_correlations.csv` | Correlation analysis |
| `results/news_tweet_linked_v2.csv` | News-tweet linked dataset (35 events) |
| `results/market_movers_no_news.csv` | Top market movers without news coverage |

---

## Potential Next Steps

### 1. Fill News Coverage Gaps
- 20 top market-moving tweets still have no news attribution
- Includes: -47.64% (2025-04-08 tariff), -28.11% (2026-01-14 Greenland)
- Could search additional news sources (Bloomberg, Reuters)

### 2. Formal Write-Up
- Convert `ANALYSIS_SUMMARY.md` into paper-ready LaTeX document
- Add literature review and methodology sections
- Format tables for academic publication

### 3. Visualizations
- Event study cumulative abnormal returns plot
- Safe haven correlation scatter plots
- Time series of coercive tweet frequency

### 4. Robustness Checks
- Different return windows (2-min, 120-min)
- First term vs second term comparison
- Weekday vs weekend posting patterns
- Market session analysis (premarket vs regular hours)

### 5. Extended Analysis
- Sector-level impacts (financials, tech, energy)
- VIX response to coercive tweets
- Cross-asset correlations (gold, Bitcoin)

---

## Lessons Learned

### Data Collection

**Twitter Archive CSV Parsing**
- The CSV has complex quoting with commas inside tweet text
- Don't use `pd.read_csv()` directly - it fails on malformed rows
- Use manual parsing: `line.split(', ', 3)` to split on first 3 commas only

**FRED Data**
- `pandas_datareader` has Python 3.12 compatibility issues (missing `distutils`)
- Use `requests` library to fetch CSV directly

**WRDS TAQ Data**
- Data format is `taqm_YYYY.ctm_YYYYMMDD` (per-day tables)
- Full year queries timeout - query by specific dates only
- Credentials stored in `~/.pgpass` after first interactive login

**Factiva Parsing**
- Multiple parsed versions may exist - always verify data quality
- Use `factiva_parsed_v2.csv` (100% valid dates), NOT `factiva_articles_parsed.csv` (broken)

### API & Environment

**Environment Variables**
- Variables set in user's terminal don't carry over to Claude Code's bash subprocess
- User must run scripts directly in their terminal where keys are set

**Python Environments**
- System Python vs Anaconda can cause module conflicts
- WRDS package installed in Anaconda - use `/opt/anaconda3/bin/python3`

### Classification

**Cost Testing**
- Always run small test (100 posts) before full classification
- `gpt-4o-mini` is cheap and effective (~$0.60 for 31k posts)

**Checkpointing**
- Essential for long-running jobs
- Save progress every 100 posts to enable resume
