I'll now prepare a detailed, rigorous referee report for the American Economic Review. Let me analyze this paper thoroughly.

---

# REFEREE REPORT
## American Economic Review Submission

**PAPER:** "Presidential Coercion and Safe Haven Assets: Evidence from Trump's Social Media Posts"

**AUTHOR:** Jesse Schreger

---

## 1. RECOMMENDATION

**REVISE AND RESUBMIT** (with substantial revisions required)

**JUSTIFICATION:** This paper addresses an important and timely research question—the market impact of presidential geoeconomic signaling via social media—using a creative methodological approach with novel high-frequency data. The safe haven finding (asymmetry between dollar and Treasury behavior) is genuinely interesting and contributes to understanding what sustains reserve currency status. However, the paper requires major revisions before acceptance. The null aggregate result on equity returns, while potentially important, remains insufficiently explained and lacks robustness. Critical identification concerns, measurement issues, and gaps in the analysis must be addressed.

---

## 2. SUMMARY

This paper examines whether Trump's coercive social media posts move equity markets and whether U.S. safe haven assets (Treasuries, dollar) maintain their protective properties during these events. Using 30,947 presidential posts with 1,485 classified as coercive through GPT-4o-mini, the author matches these to minute-level SPY returns (2016-2026). The main finding is a null aggregate effect: mean 15-minute returns are 0.005% (p=0.376), statistically and economically insignificant. However, a striking asymmetry emerges in safe haven behavior: the dollar strengthens significantly when equities fall (correlation = -0.163, p=0.004), but Treasury yields show no meaningful relationship with equity returns (10Y correlation = -0.060, p=0.303). The paper interprets the null equity result as evidence of market learning and offers multiple mechanisms (fiscal uncertainty, tariff-induced inflation expectations, dollar substitution) to explain why Treasury safe haven properties deteriorated during policy-uncertainty events while the dollar's did not.

---

## 3. MAJOR CONCERNS

### 3.1 **Insufficient Explanation of the Null Equity Result**

**The Problem:** The core finding—no systematic effect of coercive tweets on equity returns—is presented as evidence of market learning and adaptation. However, the explanation is post-hoc and underdeveloped. Multiple mechanisms are proposed (learning, content heterogeneity, timing effects, credibility depreciation) but none is tested or quantified. This is problematic for several reasons:

- The paper observes dramatic individual events (1.4-1.5% 1-minute moves) yet claims zero aggregate effect. While the symmetric distribution partially explains this, the interpretation that markets have "learned to discount" coercive rhetoric lacks empirical support.
- If content heterogeneity (trade threats help equities, military threats hurt them) explains the null result, this should be demonstrated through disaggregated analysis, not asserted speculatively.
- The 40% of tweets posted outside trading hours explanation is interesting but not quantified. What are mean returns for trading-hour tweets only? This seems like a straightforward robustness check.
- The credibility depreciation hypothesis predicts larger early effects than late effects. The paper mentions "visual inspection suggests some support" but provides no figure, test, or coefficients.

**Why This Matters:** The null result is surprising enough to warrant AER attention only if it is convincingly explained. Current explanations are plausible but optional—readers cannot distinguish between them. The paper needs to move from speculation to evidence.

**How to Address:**
- Split the sample by trading session (regular hours vs. non-trading hours) and report separate point estimates. Are trading-hour effects meaningfully different?
- Test the credibility depreciation hypothesis explicitly by estimating rolling-window effects. Does the response to coercive tweets decline over time within each presidential term?
- Disaggregate by content type (trade threats, military threats, sanctions) if power permits. Report point estimates with confidence intervals for each category.
- Provide a more rigorous analysis of the symmetric return distribution. Why exactly 51.2% negative and 45.8% positive? Is this consistent with random variation or evidence of offsetting content?

### 3.2 **Classification Methodology Lacks Validation**

**The Problem:** The paper uses GPT-4o-mini to classify coercive content but provides minimal validation. While 35 news articles provide support for classification accuracy, this is inadequate for several reasons:

- No confusion matrix or explicit accuracy statistics are reported. The 4.8% classification rate seems plausible but is never validated against alternatives (human coding, keyword-based methods).
- Only 35 news validation articles for 1,485 classified posts (2.4%) is a small validation set. What fraction of coercive posts actually generated market-moving news coverage? This may indicate measurement error.
- No assessment of classification patterns by content type. Are trade threats classified reliably? Military threats? This matters because false positives in specific categories would bias type-specific effects.
- The prompt given to GPT-4o-mini is not shown. Without reproducibility, readers cannot assess whether different prompting strategies would yield different classifications.
- No discussion of how well GPT-4o-mini identifies the substantive distinction between coercive posts and other strongly-worded presidential communication (complaints, exhortations, descriptive statements).

**Why This Matters:** Measurement error in the classification variable directly affects inference. If false positives dilute effects and false negatives reduce sample size, both mechanisms bias toward null results. Given the central null finding, classification quality is critical.

**How to Address:**
- Conduct and report explicit validation: hand-code a random sample of 100-200 posts and compute precision/recall statistics. What is the agreement rate with GPT classification?
- Show the exact prompt used for classification.
- Report correlations between classification output and alternative approaches (keyword-based classification, alternative LLMs).
- Conduct classification sensitivity analysis: if false positive rate is X%, what happens to point estimates?

### 3.3 **Safe Haven Analysis Lacks Depth and Sensitivity Testing**

**The Problem:** The safe haven finding—the divergence between dollar and Treasury behavior—is the paper's most interesting contribution. However, the analysis is surprisingly thin:

- Safe haven correlations are computed across all 300 coercive days using daily data. No subsample analysis by time period, event type, or market condition distinguishes different coercive episodes.
- The paper claims Treasury safe haven behavior "weakens" but the 10Y correlation (-0.060) is both statistically insignificant and economically negligible. The interpretation that this represents meaningful impairment is debatable.
- No control for contemporaneous factors affecting Treasury yields. Yields respond to Fed policy, inflation expectations, fiscal announcements, and other factors beyond equities. The correlation reflects net effects after all these forces, not a pure "safe haven" relationship.
- No comparison to a control period or historical baseline. Safe haven correlations naturally vary over time. Is the -0.060 correlation (10Y Treasury) anomalously weak relative to other periods? Relative to other presidents?
- The term structure pattern (weakening from 2Y to 30Y) is interpreted as supporting fiscal risk concerns, but no model quantifies this or distinguishes from the tariff-inflation channel also proposed.

**Why This Matters:** The safe haven divergence is presented as novel and important, but without robustness checks and comparisons, it remains an interesting observation rather than a robust finding.

**How to Address:**
- Compute safe haven correlations for the same dates but excluding coercive posts (placebo test). Is the Treasury correlation meaningfully different on coercive days vs. other days?
- Compare safe haven correlations in the Trump sample to other historical periods (pre-Trump, non-U.S. leaders). Is the Treasury safe haven behavior truly anomalous?
- Disaggregate by event type. Do trade-threat days differ from military-threat days in safe haven behavior?
- Control for contemporaneous information: run a regression of Treasury returns on SPY returns controlling for Fed policy surprises, inflation surprises, and fiscal surprises on coercive days.
- Provide a more explicit test of the fiscal vs. inflation channels. Can these be distinguished empirically?

### 3.4 **Causal Identification Concerns**

**The Problem:** While the author acknowledges reverse causality and endogeneity concerns, the treatment is insufficient:

- The hypothesis is that tweets cause market moves. But tweets are posted by a human agent responding to conditions. A president observing market weakness might post reassuring content. A president sensing complacency might post warnings. The 2-minute timing window mitigates but does not eliminate these concerns.
- The news validation exercise (35 articles attributing market moves to tweets) is helpful but limited. These are likely highly salient, move-causing tweets. The average tweet in the sample may operate differently.
- No test of the direction of causality. Could high-frequency volatility be independently driven by market factors, with tweets merely coinciding?

**Why This Matters:** For an AER paper, clean causal identification is essential. The current discussion acknowledges limitations but does not address them.

**How to Address:**
- Implement an instrumental variables strategy if possible. Can exogenous variation in tweet timing (e.g., tweets posted during off-hours hours when markets are closed) identify the causal effect?
- Conduct a placebo test: do returns following non-coercive tweets from the same author differ systematically? If tweets are purely endogenous to market conditions, returns after non-coercive tweets should be similar.
- Examine whether tweets that reference very recent market movements (e.g., posted after a sharp market move) have different return effects than other tweets.

### 3.5 **Data Quality and Measurement Issues**

**The Problem:** Several data-related issues require attention:

- High-frequency equity data are notoriously noisy. The paper uses 2-minute tolerance windows and filters bad ticks, but these procedures are mechanical. Are results robust to alternative matching windows (1 minute, 3 minutes)?
- Some tweets occur during pre-market and after-hours trading (4:00 AM - 9:30 AM, 4:00 PM - 8:00 PM) with far lower liquidity. Should these be analyzed separately? The matching algorithm maps post-closure tweets to the next session open—is this appropriate for a market efficiency test?
- The return windows (5, 15, 30, 60 minutes) span different market microstructure environments. Five-minute returns may be dominated by bid-ask bounce; 60-minute returns may include confounding news. Which window is most appropriate? The paper applies Bonferroni correction but reports all windows.
- Treasury yield data are from FRED (daily levels, not intraday changes). Safe haven analysis cannot examine the minute-by-minute dynamics explored for equities. This asymmetry limits the comprehensiveness of the comparison.

**Why This Matters:** The null equity result depends on data quality. If measurement error is substantial, true effects may be obscured.

**How to Address:**
- Report results for alternative time windows and matching tolerances as sensitivity checks.
- Separate trading-hour from non-trading-hour results explicitly.
- Justify the choice of primary window (e.g., 15 minutes) rather than reporting all four equally.
- Obtain intraday Treasury yield data if available (e.g., from bond transaction data) to match the granularity of equity analysis.

### 3.6 **Limited Scope and Generalizability**

**The Problem:** The paper examines only Trump's tweets across two presidential terms. This scope is both a strength (rich laboratory) and a limitation:

- Trump is uniquely active on social media. Would similar patterns emerge for a typical president? Are findings specific to Trump's credibility, communication style, or rhetorical choices?
- The first term (2016-2021) is the relevant period for understanding market learning, but the second term (2024-2026) is very recent and short (14 months). Is 14 months sufficient to assess whether learning persists?
- The paper does not compare to other event sources. Do presidential speeches, congressional testimony, or Fed announcements show similar patterns? If so, the findings are about communication generally, not tweets specifically.
- External validity is limited. The paper acknowledges this but it remains a concern for an AER submission seeking general insights about safe assets and market microstructure.

**Why This Matters:** AER values papers that advance general understanding, not just context-specific findings. The paper should clarify what implications generalize beyond Trump.

**How to Address:**
- Conduct a simple robustness check: do other sources of presidential communication (speeches, statements) show similar null aggregate effects? If safe haven behavior is specific to tweets, highlight this; if it's general to presidential communication, the implications are broader.
- Explicitly discuss which mechanisms (market learning, content heterogeneity, credibility dynamics) are Trump-specific vs. potentially general.

### 3.7 **Missing Robustness Checks**

**The Problem:** The paper lacks several standard robustness checks:

- No discussion of outlier sensitivity. The paper filters returns exceeding ±8% in 15-minute windows, but are results driven by a few extreme events? How many observations are excluded?
- No analysis of whether results differ by market regime (high/low volatility, bull/bear markets). Markets might process coercive tweets differently in different states.
- No sub-sample analysis by specific threat type (trade, military, sanctions). The 4.8% overall rate masks heterogeneity. How many observations fall into each category?
- No test for drift or time-series patterns in the dependent variable. Do markets show systematic momentum or mean reversion following coercive posts?
- No cross-sectional analysis by firm characteristics. Are stock-level effects heterogeneous? Do exporters respond differently than non-exporters?

**Why This Matters:** A null aggregate result is more convincing if it holds across specifications and subgroups. Narrow results seem fragile.

**How to Address:**
- Report how many observations are excluded as outliers. Assess results with and without extreme observations.
- Stratify by market volatility and report separate estimates.
- Disaggregate by threat type with sufficient sample sizes, or acknowledge when samples are too small.
- Brief discussion of mean reversion or drift patterns would strengthen the finding.

---

## 4. MINOR COMMENTS

### 4.1 Presentation and Clarity

- **Line 60:** The opening anecdotes are vivid but dense. Breaking them into separate sentences or reducing to 2-3 examples would improve readability.

- **Line 109-110:** The definition of "coercive content" mixes explicit definitions with examples. Tighter logical organization would help: first define the genus (threats), then list species (trade, military, etc.).

- **Figure 1 (CAR):** The confidence intervals span roughly ±0.20% at 15 minutes. The note should explicitly state that these intervals are consistent with both null effects and economically meaningful effects (e.g., ±0.15% = $150M on a $1B portfolio). This clarifies the precision of the estimate.

- **Table 1:** Caption mentions "Daily Average" but doesn't clarify: is this among days with coercive posts, or across all trading days? Clarify.

- **Section 3.2 (Safe Haven Methodology):** The paper defines safe haven behavior but doesn't explain why Pearson correlations across days is the right statistical approach. An alternative would be event-day dummies in a regression framework, which allows for covariate control. Brief justification of the chosen methodology would strengthen this section.

- **Discussion section:** At 8,000+ words, this is longer than the results section (2,000 words). While interpretation is valuable, this imbalance is unusual for AER. Consider moving some speculative discussion to appendix or shortening.

### 4.2 Technical Issues

- **Equation for matching:** The paper states the matching algorithm requires "the nearest bar is within a 2-minute tolerance window" (p. 180). What fraction of events fall outside this window and are therefore excluded? The selection mechanism matters for interpretation.

- **Bonferroni correction:** The paper applies Bonferroni to four return windows (5, 15, 30, 60 min), yielding α = 0.0125. This is conservative but also arbitrary. The windows are not independent tests; they are nested (15-min returns include 5-min moves). Discuss why Bonferroni is appropriate here or consider alternatives (e.g., focus on one primary window).

- **News validation (p. 161):** The search criteria include "market movements" and "causation language." These criteria are vague. How explicit must the attribution be? Did you exclude articles saying "Trump's tweet came amid market losses" (correlation) vs. "Trump's tweet caused market losses" (causation)? Explicit criteria would strengthen reproducibility.

### 4.3 Writing and Exposition

- **Line 315 onwards (Discussion):** The discussion frequently uses phrases like "we conjecture" and "we propose" without formal testing. These speculations are valuable but should be labeled as post-hoc explanations rather than findings.

- **Page 350:** "This policy channel for safe haven impairment has not been documented previously." Verify this claim with a more thorough literature review. Similar mechanisms may have been studied under different names (e.g., "policy credibility" effects on safe assets).

- **Figure notes:** The figure notes are extremely detailed (100+ words for some figures). While comprehensiveness is good, consider whether brevity would improve readability.

### 4.4 Missing Literature

- The paper does not cite recent work on "inflation illusion" or inflation expectations channels during tariff episodes. See, e.g., recent work on tariff pass-through to inflation expectations.

- Limited engagement with the "convenience yield" literature on Treasuries (cited but not deeply discussed). How does the safe haven impairment relate to convenience yield compression?

- The paper could strengthen its political economy framing by citing work on presidential credibility and currency hegemony, e.g., Helleiner and others on the political foundations of the dollar's status.

### 4.5 Specific Data Clarifications Needed

- **Table 2:** The summary statistics show 598 events for 15-minute window analysis but 612 for 5-minute. Why is N smaller for longer windows? Is this attrition due to timing (post-market close, for example)? Explain.

- **Trade-weighted dollar index:** Using DTWEXBGS (broad index) is appropriate but note that responses may differ for specific currency pairs (CNY, EUR) relevant to the specific coercive content. Briefly discuss whether results hold for bilateral rates.

---

## 5. SUMMARY OF REQUIRED REVISIONS

For acceptance, the paper should:

1. **Quantify the null equity result:** Move beyond post-hoc speculation by testing market learning, content heterogeneity, and credibility depreciation empirically.

2. **Validate classification:** Report precision/recall statistics and sensitivity to classification methodology.

3. **Deepen safe haven analysis:** Provide placebo tests, historical comparisons, and robustness checks to distinguish the safe haven divergence from natural variation.

4. **Strengthen causal identification:** Address reverse causality and endogeneity more rigorously.

5. **Expand robustness:** Report results by trading session, event type, market regime, and apply standard sensitivity checks.

6. **Clarify generalizability:** Explicitly discuss which findings generalize beyond Trump and which are context-specific.

---

## STRENGTHS

- Novel high-frequency dataset and identification strategy combining presidential posts with minute-level market data
- The safe haven asymmetry finding is genuinely interesting and contributes new evidence on what sustains reserve currency status
- Comprehensive literature review and clear motivation for the geoeconomic channel
- Thoughtful discussion of multiple mechanisms (learning, fiscal risk, inflation, safe haven substitution)
- Transparent discussion of limitations

---

## OVERALL ASSESSMENT

This paper makes a solid contribution to understanding geoeconomic signaling and safe asset demand. The null equity result is interesting if properly explained, and the safe haven divergence is novel. However, the paper requires substantial additional analysis to move from interesting observation to robust, publishable finding. With the revisions outlined above, this could be a strong AER paper. In its current form, it falls short of the standard for acceptance.