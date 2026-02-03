# CLAUDE CODE EXECUTION PLAN
# Trump Coercion & Safe Haven Assets Research Project

## PROJECT OVERVIEW

This project investigates whether the traditional "safe haven" status of U.S. Treasuries and the dollar has eroded in response to Trump's coercive threats toward foreign nations. The hypothesis is that at some point, markets stopped treating U.S. assets as safe havens when Trump-induced uncertainty hit equities.

---

## PHASE 1: DATA COLLECTION - TRUMP SOCIAL MEDIA POSTS

### Task 1.1: First Term Twitter Data (Jan 2017 - Jan 2021)

**Objective**: Download complete archive of Trump's tweets during first presidential term.

**Data Sources** (in order of preference):
1. Trump Twitter Archive: https://www.thetrumparchive.com/ (may have API or bulk download)
2. Internet Archive collections
3. Academic datasets (search for "Trump Twitter dataset" on Harvard Dataverse, Kaggle)
4. GitHub repositories with archived data

**Required Fields**:
- Tweet ID
- Timestamp (UTC, to millisecond if available)
- Full text content
- Retweet/quote status
- Media attachments (URLs)
- Engagement metrics (likes, retweets) if available

**Output**: `data/raw/twitter_first_term.json` or `.csv`

### Task 1.2: Second Term Twitter Data (Jan 2025 - present)

**Objective**: Collect any Twitter/X posts if Trump returned to the platform.

**Note**: Check current status of Trump's Twitter/X account. If reinstated and active, collect posts.

**Output**: `data/raw/twitter_second_term.json`

### Task 1.3: Truth Social Data (2022 - present)

**Objective**: Collect all Truth Social posts.

**Approaches**:
1. Check if Truth Social has a public API
2. Look for existing scrapers/archives on GitHub
3. Academic datasets
4. Web scraping (check ToS and robots.txt)

**Required Fields**:
- Post ID
- Timestamp (precise as possible)
- Full text content
- Media attachments

**Output**: `data/raw/truth_social_posts.json`

### Task 1.4: Merge and Standardize

**Objective**: Create unified dataset with consistent schema.

```
Schema:
{
  "id": string,
  "platform": "twitter" | "truth_social",
  "timestamp_utc": ISO 8601 datetime,
  "text": string,
  "term": "first" | "second",
  "media_urls": [string],
  "raw_source": string
}
```

**Output**: `data/processed/all_trump_posts.parquet`

---

## PHASE 2: CLASSIFICATION OF COERCIVE CONTENT

### Task 2.1: Define Classification Taxonomy

**Categories of Coercion/Threats**:

1. **TARIFF_THREAT**: Explicit threat to impose or raise tariffs
   - Example: "If China doesn't..., we will impose 25% tariffs"
   
2. **TERRITORIAL_DEMAND**: Demands for territory or territorial concessions
   - Example: Greenland purchase demands, Panama Canal rhetoric, Canada annexation
   
3. **SANCTIONS_THREAT**: Threat to impose economic sanctions
   
4. **MILITARY_THREAT**: Military posturing or threats
   - Example: "Fire and fury" toward North Korea
   
5. **TRADE_ULTIMATUM**: Demands in trade negotiations with deadline/consequences
   
6. **CURRENCY_ACCUSATION**: Accusations of currency manipulation with threatened response
   
7. **AID_THREAT**: Threats to withhold aid or support
   
8. **ALLIANCE_THREAT**: Threats regarding NATO, defense commitments
   
9. **OTHER_COERCION**: Other forms of economic/diplomatic threats

**Additional Tags**:
- `target_country`: Country being threatened
- `specific_demand`: What is being demanded
- `consequence_stated`: What consequence is threatened
- `severity`: 1-5 scale

### Task 2.2: Initial Keyword Filtering

**Objective**: Reduce dataset to candidate posts for classification.

**Keywords/Phrases to Search**:
```python
coercion_keywords = [
    # Tariff-related
    "tariff", "tariffs", "duty", "duties", "import tax",
    
    # Threat language
    "unless", "or else", "if they don't", "will pay", "consequences",
    "we will", "I will", "must", "better", "should",
    
    # Trade terms
    "trade deal", "trade war", "unfair trade", "trade deficit",
    "dumping", "cheating", "ripping off", "taking advantage",
    
    # Countries (context)
    "China", "Mexico", "Canada", "EU", "Europe", "Germany", "France",
    "Denmark", "Greenland", "Panama", "Japan", "Korea", "NATO",
    "Iran", "North Korea", "DPRK",
    
    # Sanctions
    "sanction", "sanctions", "embargo", "ban",
    
    # Military
    "military", "troops", "defense", "nuclear", "missile",
    
    # Currency
    "currency", "devalue", "manipulation", "yuan", "euro"
]
```

**Output**: `data/processed/candidate_coercive_posts.parquet`

### Task 2.3: LLM Classification

**Objective**: Use LLM to classify each candidate post.

**Prompt Template**:
```
Analyze this social media post from President Trump and determine if it contains 
a threat or coercion directed at a foreign country.

POST: "{text}"
DATE: {timestamp}

Respond in JSON format:
{
  "is_coercive": boolean,
  "confidence": 0.0-1.0,
  "category": "TARIFF_THREAT" | "TERRITORIAL_DEMAND" | "SANCTIONS_THREAT" | 
              "MILITARY_THREAT" | "TRADE_ULTIMATUM" | "CURRENCY_ACCUSATION" | 
              "AID_THREAT" | "ALLIANCE_THREAT" | "OTHER_COERCION" | null,
  "target_country": string or null,
  "specific_demand": string or null,
  "consequence_stated": string or null,
  "severity": 1-5 or null,
  "reasoning": string
}
```

**Output**: `data/processed/classified_coercive_posts.parquet`

### Task 2.4: Manual Review Sample

**Objective**: Validate LLM classifications on random sample.

- Pull 100 random classified posts
- Manual review for accuracy
- Calculate precision/recall
- Adjust classification approach if needed

**Output**: `data/validation/classification_validation.csv`

---

## PHASE 3: HIGH-FREQUENCY EQUITY MARKET DATA

### Task 3.1: Identify Data Sources

**Required Data**:
- S&P 500 Index (SPX) - minute-level or tick data
- S&P 500 E-mini Futures (ES) - minute-level or tick data

**Potential Sources**:
1. **Free/Academic**:
   - WRDS (if you have academic access)
   - FirstRate Data (historical minute data, reasonably priced)
   - Polygon.io (has historical minute bars)
   - Alpha Vantage (limited free tier)
   
2. **Commercial**:
   - Bloomberg Terminal
   - Refinitiv/LSEG
   - TickData
   - Kibot

**Coverage Needed**: January 2017 - present

### Task 3.2: Download Equity Data

**Required Fields**:
- Timestamp (to the minute, in UTC or with timezone)
- Open, High, Low, Close
- Volume

**Output**: 
- `data/market/spx_minute.parquet`
- `data/market/es_futures_minute.parquet`

### Task 3.3: Event Study Windows

**Objective**: For each coercive post, calculate returns in windows around the timestamp.

**Window Specifications**:
- [-5 min, +5 min] - immediate reaction
- [-15 min, +15 min] - short-term
- [-30 min, +30 min] - medium-term
- [-60 min, +60 min] - extended
- [0, +120 min] - full response

**Calculations**:
```python
for each coercive_post:
    t = post_timestamp
    
    # Align to market hours (9:30 AM - 4:00 PM ET)
    # If outside hours, use next market open or futures
    
    for window in windows:
        start = t + window[0]
        end = t + window[1]
        
        return_pct = (price[end] - price[start]) / price[start] * 100
        
        # Also calculate:
        # - Abnormal return (vs market model or historical vol)
        # - Statistical significance
```

**Output**: `data/analysis/equity_event_returns.parquet`

### Task 3.4: Identify Market-Moving Posts

**Criteria for "Market Moving"**:
- Return magnitude > 2 standard deviations of typical window return
- OR absolute return > 0.5% in 30-min window
- Consider both directions (some threats might be viewed positively)

**Output**: `data/analysis/market_moving_coercive_posts.parquet`

---

## PHASE 4: TREASURY AND DOLLAR DATA

### Task 4.1: Treasury Yield Data

**Required Series**:
- 2-Year Treasury Yield
- 5-Year Treasury Yield  
- 10-Year Treasury Yield
- 30-Year Treasury Yield

**Data Sources**:
- FRED (Federal Reserve) - daily, free
- Bloomberg/Refinitiv - intraday
- Treasury futures as proxy for intraday

### Task 4.2: Treasury Futures Data

**Contracts**:
- ZT (2-Year T-Note futures)
- ZF (5-Year T-Note futures)
- ZN (10-Year T-Note futures)
- ZB (30-Year T-Bond futures)

**Source**: CME data via same vendors as equity data

**Output**: `data/market/treasury_futures_minute.parquet`

### Task 4.3: Dollar Index Data

**Required Series**:
- DXY (US Dollar Index) - minute level
- EUR/USD
- USD/JPY
- GBP/USD

**Sources**:
- Forex data providers (OANDA, Dukascopy for historical)
- Same vendors as above

**Output**: `data/market/fx_minute.parquet`

### Task 4.4: Calculate Safe Haven Responses

**Objective**: For each market-moving coercive post, calculate Treasury and FX responses.

**Traditional Safe Haven Pattern**:
- Equity decline → Treasury yields FALL (prices rise)
- Equity decline → Dollar STRENGTHENS

**Calculate**:
```python
for each market_moving_post:
    equity_return = ... # from Phase 3
    
    treasury_yield_change = yield[t+window] - yield[t-5min]
    treasury_futures_return = ...
    
    dollar_return = dxy[t+window] / dxy[t-5min] - 1
    
    # Correlation/regression:
    # Is yield_change negatively correlated with equity_return?
    # Is dollar_return negatively correlated with equity_return?
```

**Output**: `data/analysis/safe_haven_responses.parquet`

---

## PHASE 5: STRUCTURAL BREAK ANALYSIS

### Task 5.1: Time Series of Safe Haven Betas

**Objective**: Calculate rolling measure of safe-haven relationship.

```python
# For each coercive-tweet-induced equity move:
# Regress Treasury/Dollar response on equity response

# Rolling window (e.g., 20 events):
beta_treasury[t] = cov(equity_return, yield_change) / var(equity_return)
beta_dollar[t] = cov(equity_return, dollar_return) / var(equity_return)

# Traditional safe haven: beta_treasury < 0, beta_dollar < 0
# Breakdown: betas approach 0 or become positive
```

**Output**: `data/analysis/rolling_safe_haven_betas.parquet`

### Task 5.2: Formal Structural Break Tests

**Methods**:
1. **Chow Test**: Test for break at specific candidate dates
   - End of first term
   - Specific events (e.g., Jan 6, debt ceiling fights)
   
2. **Bai-Perron Test**: Estimate unknown break dates
   
3. **CUSUM Test**: Cumulative sum test for parameter stability

4. **Quandt Likelihood Ratio**: Sup-Wald test for unknown break point

**Libraries**: `statsmodels`, `arch`, custom implementation

**Output**: `data/analysis/structural_break_tests.json`

### Task 5.3: Regime Analysis

**Objective**: Compare safe-haven behavior across regimes.

**Regime Definitions**:
- First Term Early (2017-2018)
- First Term Late (2019-2020)
- Second Term (2025+)
- Pre/post identified structural break

**For Each Regime Calculate**:
- Average safe-haven beta
- Significance of relationship
- Frequency of "traditional" vs "breakdown" responses

**Output**: `data/analysis/regime_comparison.parquet`

---

## PHASE 6: RESULTS AND VISUALIZATION

### Task 6.1: Summary Statistics

- Total posts collected by platform/term
- Number classified as coercive by category
- Number of market-moving coercive posts
- Distribution of equity responses

### Task 6.2: Key Visualizations

1. **Timeline of Coercive Posts**: Scatter plot with equity response on y-axis
2. **Safe Haven Beta Over Time**: Line chart showing rolling beta
3. **Regime Comparison**: Bar chart of average responses by regime
4. **Structural Break Visualization**: CUSUM plot with break points marked
5. **Scatter: Equity Return vs Treasury/Dollar Response**: By regime, with regression lines

### Task 6.3: Statistical Tables

- Event study results table
- Structural break test results
- Regime comparison with confidence intervals

**Output**: `outputs/figures/` and `outputs/tables/`

---

## DIRECTORY STRUCTURE

```
trump_coercion_safe_haven/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/
│   │   ├── twitter_first_term.json
│   │   ├── twitter_second_term.json
│   │   └── truth_social_posts.json
│   ├── processed/
│   │   ├── all_trump_posts.parquet
│   │   ├── candidate_coercive_posts.parquet
│   │   └── classified_coercive_posts.parquet
│   ├── market/
│   │   ├── spx_minute.parquet
│   │   ├── es_futures_minute.parquet
│   │   ├── treasury_futures_minute.parquet
│   │   └── fx_minute.parquet
│   ├── analysis/
│   │   ├── equity_event_returns.parquet
│   │   ├── market_moving_coercive_posts.parquet
│   │   ├── safe_haven_responses.parquet
│   │   ├── rolling_safe_haven_betas.parquet
│   │   └── structural_break_tests.json
│   └── validation/
│       └── classification_validation.csv
├── src/
│   ├── data_collection/
│   │   ├── twitter_archive.py
│   │   ├── truth_social.py
│   │   └── market_data.py
│   ├── classification/
│   │   ├── keyword_filter.py
│   │   └── llm_classifier.py
│   ├── analysis/
│   │   ├── event_study.py
│   │   ├── safe_haven.py
│   │   └── structural_breaks.py
│   └── visualization/
│       └── plots.py
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_classification_validation.ipynb
│   └── 03_results_analysis.ipynb
└── outputs/
    ├── figures/
    └── tables/
```

---

## EXECUTION ORDER

1. **Start with Phase 1**: Data collection is the foundation
2. **Phase 2 can begin** once any social media data is available
3. **Phase 3-4 can run in parallel** with Phase 2
4. **Phase 5 requires** completion of Phases 2, 3, and 4
5. **Phase 6** is final synthesis

---

## DEPENDENCIES

```
# requirements.txt
pandas>=2.0
numpy
pyarrow  # for parquet
requests
beautifulsoup4  # for scraping if needed
anthropic  # for LLM classification
statsmodels  # for econometrics
arch  # for structural break tests
matplotlib
seaborn
plotly
jupyter
```

---

## NOTES FOR CLAUDE CODE

1. **Start by checking data availability**: Before writing collection scripts, verify which data sources are accessible and what format they provide.

2. **Handle timestamps carefully**: All timestamps must be converted to UTC and precisely aligned. Market data and social media timestamps must be synchronized.

3. **Market hours matter**: S&P 500 cash market is 9:30 AM - 4:00 PM ET. Futures trade nearly 24 hours. Consider which to use for off-hours posts.

4. **Rate limits**: Respect API rate limits for any data sources.

5. **Incremental saves**: Save intermediate results frequently. This is a large project.

6. **Reproducibility**: Set random seeds, document all data sources and versions.
