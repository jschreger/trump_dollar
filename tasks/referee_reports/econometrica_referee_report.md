Now I have read the complete paper. Let me provide a thorough and rigorous referee report for Econometrica, focusing on methodological rigor, econometric analysis, and proper inference.

---

## ECONOMETRICA REFEREE REPORT

**Paper:** "Presidential Coercion and Safe Haven Assets: Evidence from Trump's Social Media Posts"

**Author:** Jesse Schreger

---

### 1. RECOMMENDATION: **REVISE & RESUBMIT**

The paper tackles an interesting and timely question at the intersection of political economy and financial markets. The high-frequency methodology is novel for studying geoeconomic signaling, and the finding regarding divergent safe haven behavior between the dollar and Treasury securities is substantively important. However, the paper has several significant methodological and econometric weaknesses that prevent acceptance in its current form. With substantial revisions addressing the concerns below, this could become a strong contribution.

---

### 2. SUMMARY

This paper examines whether coercive social media posts by President Trump systematically impact equity markets and whether traditional safe haven assets maintain their protective properties during these events. Using a dataset of 30,947 presidential social media posts, the authors identify 1,485 (4.8%) containing coercive content (trade threats, tariff announcements, foreign policy ultimatums, etc.) and match them to minute-level SPY returns. The primary empirical finding is a null aggregate effect: mean 15-minute returns following coercive tweets are 0.005% with a t-statistic of 0.89, statistically indistinguishable from zero. The distribution of returns is approximately symmetric (51.2% negative, 45.8% positive), suggesting offsetting effects. Most strikingly, the paper documents asymmetric safe haven behavior: the dollar exhibits traditional safe haven properties (correlation with SPY = -0.163, p<0.01), while Treasury yields show weakened or absent safe haven behavior (10Y correlation = -0.060, p=0.30). The authors interpret these findings as evidence of market learning to presidential rhetoric combined with policy uncertainty undermining Treasury safe haven status.

---

### 3. MAJOR CONCERNS

#### **CONCERN 1: Severe Multiple Testing Problem Without Adequate Correction**

**The Problem:** The paper reports results across multiple tests and specifications without adequately addressing multiple testing corrections. While the authors apply Bonferroni correction for four return windows (p. 196), they do not correct for:
- Testing across multiple Treasury maturities (2Y, 10Y, 30Y) with different interpretations applied to each
- The safe haven correlation analysis itself (testing both Treasuries and dollar)
- Visual inspection of figures and selection of "illustrative events" based on post-hoc identification of extreme returns
- The comparison across presidential terms

**Why This Is a Problem:** With a p-value threshold of 0.05 and 10+ independent hypothesis tests, the probability of at least one false positive under the null (Type I error) is approximately 1 - (0.95)^10 = 40%. The safe haven findings—particularly the claim that Treasury behavior is "weakened" while the dollar is "intact"—depend critically on specific p-values that are sensitive to multiple testing bias. The 10Y Treasury correlation of -0.060 (p=0.30) is the main evidence that Treasury behavior is statistically different from the dollar (p<0.01), but this comparison lacks formal statistical testing.

**How to Address It:** 
- Implement a family-wise error rate correction across all reported tests. At minimum, report Bonferroni-corrected p-values for the safe haven correlations.
- Pre-specify the primary vs. secondary tests before analysis. 
- Formally test the null hypothesis that dollar and Treasury correlations are equal (using standard tests for difference in correlations) rather than relying on visual comparison of separate p-values.
- Either drop the "illustrative events" section entirely or make clear this is exploratory analysis not to be interpreted as causal evidence.

---

#### **CONCERN 2: Identification Problem - Endogeneity and Reverse Causality**

**The Problem:** The paper relies entirely on matching post timestamps to subsequent market returns to establish causality. However, presidents may post strategically in response to market conditions. Trump is documented observing market indicators (news cycles, futures prices) and potentially posting commentary in response. Even in the 2-minute window used for matching, reverse causality is not implausible: presidents may tweet during market turmoil to respond to market movements. The news validation exercise (35 articles attributing market moves to tweets) provides weak evidence for causality—journalists may also be engaging in post-hoc narration.

**Why This Is a Problem:** Without convincing identification, the null finding on aggregate returns could reflect: (a) truly zero effect, (b) offsetting effects, or (c) feedback effects where markets and presidential communication co-move without clear causal direction. The claim that "markets have learned to discount presidential rhetoric" (p. 313-317) requires evidence that markets are *ignoring* signals they previously responded to—i.e., evidence of changing effects over time or changing response patterns. The authors mention this pattern is "consistent" with their hypothesis (p. 329) but provide no systematic evidence.

**How to Address It:**
- Implement instrumental variables using variation in exogenous factors affecting Trump's propensity to post (time-of-day fixed effects exploiting circadian patterns, vacation schedules, documented sleep patterns) that are plausibly unrelated to market movements.
- Conduct a formal test for temporal causality: compare market responses to (a) tweets during trading hours vs. pre/post-market, and (b) systematically compare first-period responses (2016-2017, when tweets were novel) to later periods. Report regression evidence with standard errors for whether effects diminish over time.
- Augment the news validation exercise: not just whether media attributed moves to tweets, but whether the timing of tweets *preceded* media coverage and market moves.

---

#### **CONCERN 3: Classification of Coercive Content Lacks Validation**

**The Problem:** The authors classify 1,485 posts as "coercive" using GPT-4o-mini with no systematic validation. The 4.8% classification rate appears plausible, but the paper provides no evidence of:
- Inter-rater reliability (comparison to human coders)
- Sensitivity of results to classification scheme (are results driven by ambiguous marginal cases?)
- False positive/negative rates or confusion matrix
- Whether the LLM is internally consistent (testing same post multiple times)

The safe haven analysis depends critically on this classification. If the 1,485 classified posts are largely misclassified or include many irrelevant posts, the event study findings are uninterpretable. The news validation dataset (only 35 article-tweet pairs) is too small to assess classification accuracy systematically.

**Why This Is a Problem:** Without knowing the false positive rate, we cannot assess whether the null effect is driven by noise in classification. If 30% of classified posts are misclassified as coercive when they are not, this introduces substantial measurement error that biases aggregate effects toward zero. The safe haven correlations are computed on 300 "coercive tweet days"—but what percentage of posts on these days were actually coercive?

**How to Address It:**
- Manually code a random stratified sample of at least 200-300 posts and report inter-rater agreement (Cohen's kappa) with the LLM classification.
- Report sensitivity analysis: how do results change if classification threshold is adjusted (e.g., only including posts with LLM confidence >80%)?
- Provide the confusion matrix for classification errors.
- As a robustness check, implement an alternative classification scheme (keyword-based, human-coded subsample) and verify results hold.

---

#### **CONCERN 4: Safe Haven Analysis Has Serious Statistical Issues**

**The Problem:** The safe haven analysis (Table 2, p. 269) computes Pearson correlations between *daily* changes in asset prices. This creates several problems:

1. **Aggregation issue**: The paper defines events at the *minute* level (post timestamps) but tests safe haven behavior using *daily* correlations. Posts occur at various times during the day; matching daily returns to daily Treasury yields loses all high-frequency identification.

2. **Weak inference**: Testing correlations on only N=300 trading days (Table 2) produces low power. The 10Y Treasury correlation of -0.060 with SE ≈ 0.057 (approximated from the t-stat) is marginally below zero and highly uncertain.

3. **Specification choices not justified**: Why daily data for safe haven analysis when the paper emphasizes high-frequency identification? Why these three Treasury maturities and not others? This looks like cherry-picking maturities to show a monotonic pattern.

4. **No control variables**: The correlation analysis does not control for confounding factors (Fed policy announcements, economic data releases, other geopolitical events) that could affect Treasury yields independently of coercive tweets.

5. **Interpretation problem**: Even if Treasury yields are uncorrelated with equity returns on coercive tweet days, this does not prove Treasury safe haven behavior is "weakened." It might reflect that coercive tweets affect equities through channels orthogonal to traditional safe haven demand (e.g., sector-specific shocks). Proper testing requires comparison of safe haven correlations on coercive-tweet days vs. other days.

**Why This Is a Problem:** The paper's central claim—that Treasury safe haven behavior is weakened while dollar safe haven behavior is intact—rests on this comparison. But the comparison is between two correlations with overlapping confidence intervals. The dollar correlation (-0.163) has a 95% CI roughly [-0.258, -0.068]; the 10Y Treasury (-0.060) has CI roughly [-0.174, 0.054]. These overlap substantially. With N=300, the paper lacks power to detect this difference.

**How to Address It:**
- Reconstruct the analysis to match the high-frequency approach: for each coercive tweet, calculate 15-minute SPY returns and match to Treasury yield changes over the same 15-minute window. Compute correlations on 1,000+ coercive-tweet events (not 300 days), increasing power dramatically.
- Implement a formal test for whether dollar and Treasury correlations are equal (using tests for difference in correlations).
- Run a regression framework: regress SPY returns on Treasury yield changes, dollar changes, and interactions with a dummy for coercive-tweet days. This allows testing whether safe haven slopes differ on coercive-tweet days.
- Include controls for confounding events: Fed policy days, CPI releases, other major news. Report results with and without controls.

---

#### **CONCERN 5: Return Window Selection and Bad Tick Procedures Need Better Justification**

**The Problem:** The paper employs multiple return windows (5, 15, 30, 60 minutes) without clear economic motivation for window choice. While the authors provide some rationale (p. 172), why these specific windows? The choice appears somewhat arbitrary. Additionally, the "bad tick" filtering procedure is nonstandard:

- The 2% rolling median deviation threshold (p. 187) lacks justification. Why 2% and not 1% or 3%?
- The per-window return thresholds (±2% for 5 min, ±8% for 15 min, ±12% for 60 min) also lack justification. Why these specific thresholds?
- Filtering only 65 bad ticks from 487,262 observations (0.013%) seems low for TAQ data, which is known to contain frequent data quality issues.

**Why This Is a Problem:** High-frequency financial data are notoriously noisy. Bad tick filtering is critical for inference but somewhat subjective. The choice of thresholds could materially affect results. With null findings, small changes in filtering could flip conclusions.

**How to Address It:**
- Provide robustness checks with alternative filtering thresholds. Show that results hold across 1%, 2%, 3% rolling median thresholds.
- Justify window choices ex-ante based on market microstructure theory or prior evidence, not convenience.
- Report results comparing aggressively vs. conservatively filtered data.
- Compare your filtering approach to standard WRDS recommendations and verify you're using best practices.

---

#### **CONCERN 6: Statistical Power and Sample Size Design**

**The Problem:** The paper reports null results (mean return of 0.005%, p=0.38) but does not discuss statistical power. For a fixed level α=0.05, power depends on: (1) the true effect size, (2) sample size, and (3) variance. The paper has N=598 events with mean return 0.005% and SD=0.125%, yielding SE=0.125/√598≈0.0051%. With this SE, the 95% CI on mean returns is [0.005±1.96*0.0051]% = [-0.0097%, 0.0197]%. This CI is so tight that it cannot distinguish between economically zero effects and meaningful effects.

**Why This Is a Problem:** The problem is the *variance* of returns. Individual returns are noisy (SD=0.125% over 15 minutes = typical daily volatility). Even with N=598, the aggregated noise is substantial. The authors report a null effect, but:
- Did they compute statistical power a priori to design sample size?
- What is the smallest effect size detectable at 80% power? 
- Is this effect size economically meaningful?

Without power calculations, the null finding is hard to interpret. It could reflect insufficient power rather than true zero effect.

**How to Address It:**
- Conduct a power analysis post-hoc. Report the smallest effect size that could be detected at 80% power given the observed variance.
- If power is low (e.g., could only detect effects larger than the full daily S&P 500 volatility), acknowledge this limitation explicitly.
- Consider whether alternative test statistics or methods (e.g., median regression to handle outliers, signed-rank tests robust to outliers) change inference.

---

#### **CONCERN 7: Missing Robustness Checks for Key Findings**

**The Problem:** The paper lacks critical robustness checks for the safe haven findings:

1. **No subsample analysis by event type**: The 1,485 coercive tweets span trade threats, military threats, sanctions threats, diplomatic ultimatums, and institutional threats. Do these categories show different safe haven effects? With N=300 days of events, the authors could partition by content type.

2. **No time-series stability**: The paper spans 2016-2026—a decade with substantial economic and political change. Are the null findings and safe haven correlations stable across sub-periods (2016-2017, 2017-2019, 2019-2021, 2024-2026)? Visual inspection of Figure 4 (monthly frequency) shows substantial variation in coercive posting—is there corresponding variation in effects?

3. **No test for non-linear effects**: Could small individual effects aggregate to large cumulative effects? The paper implicitly assumes effects are linear and don't compound.

4. **No analysis of spillovers**: Do coercive posts about China affect China-exposed sectors more than non-China sectors? Testing asset-level responses would strengthen identification.

5. **No weather pattern tests**: Standard placebo tests (e.g., randomly shifted event dates) are absent. Do returns following randomly assigned timestamps also average zero?

**Why This Is a Problem:** The main results are presented as homogeneous across all coercive tweets and time periods. Without subsample analysis, the paper cannot assess whether findings hold broadly or are concentrated in specific content types or time periods.

**How to Address It:**
- Report results separately for each coercive content category.
- Partition sample into presidential term-based or calendar-based sub-periods and test for stability.
- Run placebo tests with randomly shifted event dates.
- Analyze sector-level responses for tweets targeting specific countries/sectors.

---

### 4. MINOR COMMENTS

1. **Notation clarity (p. 176)**: The notation switches between $R_{i,[t, t+k]}$ and $R_{[t,t+k]}$ without clear distinction. Use consistent notation.

2. **Figure quality**: Figures 1-3 are difficult to read due to small text. The confidence intervals in Figure 1 are so wide they obscure the data. Consider reorganizing the figure layout.

3. **Table 1 sample size**: The table shows "N" for returns (612, 598, 569, 529 across windows) declining as window length increases. This is mentioned briefly but not explained. Are observations dropped due to the 2-minute tolerance window or other reasons? Explain clearly.

4. **Conversion of timestamps**: The paper converts post times from UTC to ET (p. 180) but does not specify whether WRDS TAQ data are in UTC or ET. This is critical for correct matching.

5. **Matching algorithm tolerance**: Requiring the nearest price bar within 2 minutes of the post (p. 180) is reasonable, but why 2 minutes? How many events are dropped due to exceeding tolerance? Report this.

6. **Return calculation (p. 177)**: Using simple returns $R = (P_{t+k} - P_t)/P_t$ rather than log returns is fine, but the paper should justify this choice for high-frequency data or verify results hold with log returns.

7. **News validation sample**: The 35 article-tweet pairs (p. 161) come from searching for articles published within 48 hours. This window is very wide. How many articles mentioned tweets posted during vs. after-hours? How many explicitly attributed *causation* vs. just mention the coincidence?

8. **Related literature**: The paper cites Clayton et al. (2023) and Clayton et al. (2025) but the latter is described as "Working Paper." Has this been published? If not, the paper's claims should be more carefully caveated regarding prior empirical evidence on geoeconomic pressure.

9. **Interpretation of p=0.376 (Table 1, 15-min)**: With p=0.376, the mean return is only 0.89 standard errors away from zero. The paper interprets this as "null aggregate effect" which is reasonable, but could also note that point estimate is positive (though not significantly different from zero). The direction matters for interpretation.

10. **Missing discussion**: The paper speculates on market learning (p. 313-317) but this is post-hoc rationalization. Why not test this directly by comparing effects in early vs. late periods?

11. **Treasury yields as safe haven (p. 199)**: The paper defines safe haven using the Baur & Lucey (2010) framework, but that paper studies stocks-bonds-gold relationships during crises. The connection to the current study (posts during trading hours) could be clearer. Are coercive posts a "crisis" in the relevant sense?

12. **Dollar index interpretation**: The trade-weighted dollar index (DTWEXBGS) is affected by many factors beyond presidential tweets. The correlation with equity returns could reflect omitted variables. Regression analysis with controls would be stronger.

13. **Figure 4 timeline**: The figure shows coercive posts peaked in May-August 2019 and again in April 2025. The paper does not discuss whether the most market-moving events correspond to periods of highest coercive posting frequency.

---

### 5. CONCLUSION

The paper addresses a timely and important question and employs novel high-frequency methodology to study presidential communication and financial markets. The finding that Treasury safe haven behavior weakens while dollar safe haven behavior holds up during policy uncertainty events is substantively interesting and potentially important for understanding the foundations of safe asset status.

However, the paper has significant methodological weaknesses that prevent acceptance:

1. Multiple testing issues undermine confidence in the safe haven findings
2. Endogeneity concerns about reverse causality are not adequately addressed
3. Classification validation is insufficient
4. The safe haven analysis mixes high-frequency event study methodology with daily correlation analysis, creating inference problems
5. Critical robustness checks (subsample analysis, placebo tests, time stability) are absent

With substantial revisions addressing these concerns, particularly:
- Implementing high-frequency safe haven analysis with proper statistical testing of differences
- Adding credible identification strategy for causality
- Validating the LLM classification systematically
- Conducting comprehensive robustness analysis

This paper could make a valuable contribution to the geoeconomics and international finance literatures. I recommend **Revise & Resubmit** with the expectation that authors address these major concerns.