Now I'll write a comprehensive and rigorous referee report for this paper. Let me analyze it carefully.

---

# REFEREE REPORT
## Journal of Econometrics

**PAPER:** "Presidential Coercion and Safe Haven Assets: Evidence from Trump's Social Media Posts"

**AUTHOR:** Jesse Schreger (Columbia Business School)

---

## 1. RECOMMENDATION: **REVISE & RESUBMIT**

This paper makes a novel empirical contribution to the geoeconomics and asset pricing literatures by examining high-frequency market reactions to presidential social media communication. The core findings are interesting: null aggregate effects on equity returns combined with asymmetric safe haven behavior (dollar maintains safe haven status while Treasury bonds do not). The work is technically competent overall, with careful attention to data cleaning and multiple robustness checks discussed in the text. However, there are significant econometric concerns regarding identification, measurement error from ML classification, statistical inference procedures, and the validity of causal claims. These issues must be addressed before publication. The paper is suitable for resubmission pending major revisions addressing the concerns below.

---

## 2. SUMMARY

This paper investigates whether coercive presidential social media posts (trade threats, tariff announcements, sanctions warnings, military threats, diplomatic ultimatums) move financial markets and whether safe haven assets maintain their protective properties during these policy-induced volatility events. Using 30,947 presidential social media posts spanning November 2016–January 2026, the author identifies 1,485 (4.8%) coercive posts through GPT-4o-mini classification and matches them to minute-level SPY returns from WRDS TAQ data and daily Treasury/dollar data from FRED.

The methodology employs standard event study design with 5-, 15-, 30-, and 60-minute return windows, combined with safe haven analysis following Baur & Lucey (2010) that examines correlation between equity returns and Treasury/dollar movements on days containing coercive posts. The paper documents three main empirical findings: (1) mean returns following coercive tweets are economically and statistically indistinguishable from zero across all time windows; (2) the dollar exhibits robust negative correlation with SPY returns (ρ = -0.163, p = 0.004), confirming traditional safe haven behavior; (3) Treasury yields show weakened or absent safe haven correlations, with the 10-year yield showing near-zero correlation (ρ = -0.060, p = 0.303) and the 30-year yield essentially zero correlation (ρ = +0.009, p = 0.881).

---

## 3. MAJOR CONCERNS

### CONCERN 1: Measurement Error in GPT-Based Classification and Econometric Implications

**The Problem:**

The classification of "coercive content" is central to the entire analysis, yet it is implemented using GPT-4o-mini without any validation of classification accuracy. The paper reports that 4.8% of 30,947 posts are classified as coercive (1,485 posts) but provides no information about:

- **False positive rate:** How many non-coercive posts were incorrectly classified as coercive?
- **False negative rate:** How many truly coercive posts were missed?
- **Classification accuracy metrics:** No confusion matrix, precision, recall, F1-score, or any standard ML evaluation metrics are reported
- **Inter-rater reliability:** No comparison with alternative classifiers or human coding on a validation sample

The authors mention a "news validation dataset" with only 35 article-tweet pairs confirming causation attribution, but this is insufficient to validate classification accuracy. Finding that some posts were covered by news media does not tell us the accuracy of the binary classification scheme.

**Why This Is Econometrically Problematic:**

Measurement error in the treatment indicator (whether a post is coercive or not) has well-understood consequences:

1. **Attenuation bias:** If approximately 50% of posts are misclassified (false positives + false negatives), the estimated effect is attenuated toward zero. The null finding on aggregate returns could reflect classification error rather than true economic effects.

2. **Differential bias:** If classification errors are correlated with market conditions (e.g., GPT is more likely to classify posts as coercive during volatile periods), this introduces bias beyond simple attenuation.

3. **Invalid inference:** All standard errors, t-statistics, and p-values assume the classification is accurate. If classification error is substantial, reported significance levels are misleading.

4. **Unobservable heterogeneity:** Posts classified as coercive likely vary substantially in their actual coerciveness. Aggregating heterogeneous treatment effects when treatment is measured with error compounds both attenuation and heterogeneity bias.

**How to Address:**

1. **Manually code a validation sample:** Have 2-3 research assistants independently code 200-300 randomly selected posts (10% sample) as coercive/non-coercive. Calculate inter-rater agreement (Cohen's kappa), confusion matrix, precision, and recall.

2. **Assess sensitivity to classification:** Report results under alternative classification schemes (e.g., higher confidence thresholds from GPT; alternative NLP models; keyword-based approaches). Show how results change across classification approaches.

3. **Implement measurement error correction:** Use the estimated classification error rates to bound the true effect using approaches from Blackwell et al. (2018) or similar measurement error frameworks. Report confidence intervals for the true effect accounting for classification uncertainty.

4. **Heterogeneous effects by content type:** Instead of treating all coercive posts identically, separately analyze trade threats, military threats, sanctions threats, etc., which may have more easily verifiable coerciveness and distinct market impacts.

---

### CONCERN 2: Identification and Reverse Causality

**The Problem:**

The paper claims to estimate causal effects of presidential posts on market returns, but the identification strategy relies primarily on timing—posts are timestamped to the minute, and returns are measured in narrow windows following posts. This is not sufficient to rule out reverse causality or simultaneity bias.

**Specific Identification Threats:**

1. **Endogenous posting timing:** The president (or staff managing the account) observes market conditions and may time posts strategically. If markets are falling, a president might post aggressive rhetoric; if markets are rising, might post conciliatory messages. This would impart correlation between post content/timing and subsequent returns that is not causal.

2. **Confounding by market expectations:** Markets may be reacting to other information arriving at the same time as the tweet (news about China, Fed policy, earnings, etc.). Matching posts to minute-level returns does not rule out simultaneity with other news.

3. **Insufficient window length:** While 1-2 minute windows reduce confounding concerns, they are not zero. News spreads quickly on social media. A major macroeconomic announcement could arrive simultaneously with or just before a presidential tweet.

The authors acknowledge reverse causality is possible ("may respond to market conditions") but argue high-frequency methodology and news validation provide supporting evidence. This is insufficient.

**Why This Matters Econometrically:**

The paper's main findings hinge on causal interpretation:
- The "market learning hypothesis" (markets learn not to react because threats aren't implemented) requires causal interpretation of past tweet-return correlations.
- Safe haven analysis relies on causal claims about how policy uncertainty affects Treasury-equity correlations.

Without resolving identification, these interpretations lack foundation.

**How to Address:**

1. **Use instrumental variables or natural experiments:** Restrict analysis to posts occurring at times unlikely to coincide with other news (e.g., early morning pre-market, exclude Fed event windows, earnings dates). Compare effects across these restricted samples.

2. **Implement Granger causality tests:** Test whether past tweet content predicts future returns controlling for past returns and other standard predictors. While not definitive, this provides evidence on causal direction.

3. **News arrival analysis:** Cross-reference major news events (Fed announcements, earnings, macroeconomic data releases) with tweet timestamps. Exclude or down-weight observations with simultaneous news arrivals.

4. **Quantify and bound endogenous timing:** If presidents preferentially tweet during market stress, estimate the magnitude of this selection. Report results under assumptions about the degree of endogenous timing.

---

### CONCERN 3: Multiple Testing and Appropriate Standard Errors

**The Problem:**

The paper applies a Bonferroni correction for multiple testing across the four return windows (5, 15, 30, 60 minutes), yielding α_adjusted = 0.05/4 = 0.0125. However, multiple other hypothesis tests are conducted without correction:

1. **Safe haven tests:** Four separate correlation tests (2Y, 10Y, 30Y Treasury yields + dollar index). The 10Y yield shows p = 0.303, and dollar index shows p = 0.004. No multiple testing correction is applied.

2. **Subgroup analyses mentioned in text:** Analysis by presidential term (first vs. second), by trading session (regular hours, pre-market, after-hours), temporal patterns (suggesting stronger effects early in sample), etc. No corrections reported.

3. **Implicit comparison across event types:** While not formally tested, the paper distinguishes trade threats, military threats, sanctions, diplomatic ultimatums, and institutional challenges. Different effects across categories are not formal tests but imply multiple comparisons.

**Why This Matters:**

If these tests are all conducted, even under the null hypothesis of no effects, we expect spurious significance. With ~8-10 independent tests, we expect ~0.4-0.5 false positives at the 5% level. The dollar index result (p = 0.004) becomes less compelling if it emerged from multiple comparisons.

**Statistical Inference Problem:**

Standard errors reported in the tables assume iid observations, but several concerns arise:

1. **Clustering:** The paper matches multiple tweets to market returns on the same trading day. Returns are likely correlated within days due to intraday price discovery. Standard errors should be clustered by trading date.

2. **Time-series dependence:** SPY returns exhibit strong autocorrelation and volatility clustering (GARCH effects). The simple standard error formula $\hat{\sigma}_R / \sqrt{N}$ underestimates standard errors under positive autocorrelation.

3. **Heteroskedasticity:** Volatility varies substantially over time and within days. The paper uses simple heteroskedasticity-robust standard errors (if at all)? Not explicitly stated.

**How to Address:**

1. **Formal multiple testing correction:** Apply Bonferroni, Holm, or False Discovery Rate (FDR) correction across all hypothesis tests. Report adjusted p-values and explain which tests survive correction.

2. **Cluster-robust inference:** Report standard errors clustered by trading date to account for within-day correlation of returns following multiple tweets.

3. **Time-series adjustments:** Use heteroskedasticity-consistent and autocorrelation-consistent (HAC) standard errors (e.g., Newey-West). For intraday high-frequency data, consider microstructure-robust approaches.

4. **Pre-registration or controlled comparison:** If the paper conducts exploratory analysis (subgroup comparisons, event type heterogeneity), separate this from confirmatory inference. Report exploratory findings as descriptive, not as formal hypothesis tests.

---

### CONCERN 4: Safe Haven Analysis - Problematic Correlation-Based Inference

**The Problem:**

The safe haven analysis relies on Pearson correlation coefficients computed on N = 300 trading days (for Treasury yields) and N = 318 trading days (for dollar index). These correlations are presented as evidence of whether each asset maintains safe haven status.

**Specific Issues:**

1. **Weak identification of safe haven behavior:** Traditional safe haven analysis (Baur & Lucey 2010) examines whether correlations change conditional on market stress. The paper reports unconditional correlations computed only on "coercive tweet days." This is not the same as conditioning on market stress—many coercive tweet days likely have normal or below-average volatility.

   Example: If a coercive tweet occurs but markets are calm, that day shouldn't contribute to safe haven identification. The paper should compare correlations on high-volatility days with coercive tweets to baseline correlations on other high-volatility days.

2. **Sample selection bias:** N = 300-318 observations is small for correlation analysis. More importantly, these are *selected* days—days on which the president posted coercive content. If presidential posting behavior is correlated with market conditions (e.g., the president posts more during market stress, or less during crises), this introduces selection bias.

3. **Endogenous conditioning:** By conditioning the correlation analysis on the presence of coercive posts, the paper endogenously selects a subset of days. If coercive posts are more likely during uncertain times, this selection alters the interpretation of correlations.

4. **Lack of baseline comparison:** No comparison is provided between safe haven correlations on coercive tweet days versus other days. Without this comparison, cannot conclude that safe haven behavior "weakened" specifically during coercive tweet events—it may simply reflect overall changes in correlations over the sample period.

**Econometric Implications:**

The null finding for Treasury safe haven (ρ = -0.060, p = 0.303 for 10Y yield) is interpreted as "Treasuries lost safe haven status." But this requires establishing a baseline. What was the correlation between equity returns and 10Y yields on *non-coercive tweet days*? If that correlation was also near zero, then Treasuries never served as safe havens during the Trump era (unrelated to coercive tweets). If the baseline correlation was significantly negative, then the comparison shows weakening safe haven behavior *conditional on coercive tweets*.

**How to Address:**

1. **Explicit baseline comparison:** Report safe haven correlations on three types of days:
   - Days with coercive tweets
   - High-volatility days without coercive tweets (top quartile SPY daily volatility)
   - All other days
   
   Test whether correlations differ significantly across groups using Fisher z-tests or regression-based approaches allowing for time-varying correlations.

2. **Formal definition of market stress:** Instead of "coercive tweet days," use a formal measure: days with SPY returns in the bottom 10th percentile, or days with realized volatility in the top quartile. Then test whether safe haven correlations in this stress regime differ on days with coercive tweets vs. without.

3. **Time-varying correlation models:** Implement dynamic conditional correlation (DCC) models or rolling-window correlations to examine whether the correlation between equity returns and Treasury yields/dollar changes systematically during periods of heightened presidential rhetoric.

4. **Robustness to measurement of safe haven:** Instead of using Pearson correlation, examine:
   - Tail dependence using copula methods (Baur & Lucey 2010 use quantile correlations)
   - Beta in down markets (what happens to Treasury returns when SPY falls >2%?)
   - Flight-to-quality measure: the magnitude of Treasury price increases on days with large equity declines

---

### CONCERN 5: Event Study Design - Missing Details and Assumptions

**The Problem:**

The event study implementation has several under-specified aspects that affect validity of inference:

1. **Treatment of non-market-hours posts:** The paper states that posts occurring outside trading hours (40% of sample) are matched to "the opening price bar of the next trading session." This introduces overnight risk and opening-session dynamics that are distinct from intraday event effects. How many observations fall into this category? Are results robust to excluding them?

2. **Ambiguous matching procedure:** The matching algorithm requires the nearest price bar to fall "within a 2-minute tolerance window." What happens if no bar falls within this window? Are such observations excluded? How many observations are lost? This is not clearly stated.

3. **Return calculation methodology:** The paper uses simple percentage returns rather than log returns. For minute-level data, this is typically appropriate. However, with some observations showing returns of ±2.45% (30-minute window), is the simple return approximation sufficient? What would results show with log returns?

4. **Window selection:** Why these specific windows (5, 15, 30, 60 minutes)? Is there economic justification, or were windows chosen post-hoc? If multiple windows were evaluated and these selected based on results, this introduces p-hacking.

5. **Definition of "bad ticks":** The rolling median filter removes observations where price deviation exceeds 2% in an 11-bar window. This is a conservative threshold but ad-hoc. Sensitivity to this threshold is not reported.

**How to Address:**

1. **Report detailed matching statistics:** State exactly how many observations are excluded due to: (a) no matching bar found; (b) matching bar outside tolerance window; (c) bad tick filters; (d) outlier exclusion (return thresholds). Provide breakdown for each return window.

2. **Separate analysis by post timing:** Report results separately for: (a) posts during regular trading hours; (b) pre-market posts; (c) after-hours/overnight posts. Test whether effects differ significantly across categories.

3. **Robustness checks:** Report results with alternative window definitions, alternative matching tolerance (1-min vs. 3-min), and alternative bad-tick thresholds. Verify that null result is robust.

4. **Economic vs. statistical significance:** The paper argues that mean returns are "economically negligible" (0.005% = $50,000 per $1B portfolio). But for institutional traders operating with leverage, 0.005% returns compounded over thousands of events may be economically meaningful. Discuss practical significance more carefully.

---

### CONCERN 6: Sample Selection and Generalizability

**The Problem:**

The analysis is confined to tweets occurring during the Trump presidency and Twitter/Truth Social platforms. The paper acknowledges this limitation but does not adequately address implications for inference.

1. **Unique characteristics of Trump communication:** "No prior president has used social media as extensively or as consequentially." This uniqueness means results may not generalize to other presidents or future administrations. The paper's findings reflect Trump-specific credibility dynamics (market learning that Trump tweets often don't result in implemented policy), not universal properties of presidential communication.

2. **Selection of platforms:** The paper combines Twitter (2016-2021) with Truth Social (2024-2026), two platforms with potentially different audiences and reach. Are coercive post rates and market impacts comparable across platforms? The paper reports 4.3% coercive rate on Twitter vs. 8.4% on Truth Social—a substantial difference. Are results robust to platform differences?

3. **Survivor bias and data quality:** The Twitter archive comes from GitHub; Truth Social data from "CNN's Truth Social scraper." Are these sources complete and comparable? Are there missing posts or classification artifacts specific to each source?

4. **External validity:** Findings cannot be extrapolated to: (a) other presidents; (b) other countries; (c) other communication channels; (d) future periods when market learning about social media communication may differ.

**Econometric Implication:**

The null effect on aggregate returns could reflect Trump-specific dynamics: markets learned Trump doesn't follow through (credibility depreciation), so tweets don't move prices. A different president with higher credibility might generate significant market reactions. This is not a general finding about presidential communication effects.

**How to Address:**

1. **Discuss and quantify Trump-specific factors:** Analyze whether the null effect reflects:
   - Credibility depreciation (larger effects early in sample? yes, mentioned in discussion)
   - Platform differences (effects differ between Twitter vs. Truth Social?)
   - Specific policy domains (tariff threats moved markets differently in 2019 vs. 2025?)

2. **Comparison periods:** If data permit, compare market reactions to non-Trump tweets (e.g., tweets from other Republican leaders, Treasury officials). Do these move markets differently?

3. **Explicit caveats on generalizability:** Clearly state that findings apply specifically to Trump-era communication and explicitly caution against extrapolating to other presidents.

---

### CONCERN 7: Safe Haven Safe Haven Analysis - Dollar Finding Needs Robustness Checks

**The Problem:**

The dollar result (ρ = -0.163, p = 0.004) is presented as strong evidence that the dollar maintains safe haven status. However, this finding requires scrutiny:

1. **Time-series variation:** Is this correlation stable across the sample period? The first term (2016-2021) vs. second term (2024-2026) may show different dollar-equity relationships. Rolling-window correlations would show whether this relationship is stable or deteriorating.

2. **Other competing safe havens:** Gold, Swiss franc, Japanese yen are traditional safe haven assets. Are correlations with these assets also negative (intact safe haven status) or different from the dollar? If gold doesn't maintain safe haven during coercive tweets either, this is different from a finding unique to the dollar.

3. **Confounding by financial conditions:** The dollar appreciation could reflect changes in financial conditions (VIX, credit spreads) rather than safe haven demand. If Fed policy uncertainty rose during coercive tweet episodes, this would increase demand for dollar AND equity volatility, generating spurious correlation.

4. **Measurement of "dollar":** The paper uses the trade-weighted dollar index (DTWEXBGS). This index reflects dollar movements against a basket of currencies. Are results robust to using bilateral exchange rates (EUR/USD, GBP/USD, JPY/USD)? Different currencies may have different safe haven properties.

**How to Address:**

1. **Stability analysis:** Report rolling-window correlations (e.g., 60-day or 120-day rolling windows) between SPY and dollar index over the full sample period. Plot over time. Test whether correlations have trended toward zero over time.

2. **Comparison to other safe assets:** Report correlations between SPY and gold prices, SPY and Swiss franc, SPY and Japanese yen on coercive tweet days. Compare to dollar correlation.

3. **Control for financial conditions:** In multivariate regression framework, include VIX, credit spreads, or financial stress indices as controls. Does the dollar correlation remain significant after controlling for general financial conditions?

4. **Robustness to exchange rate measures:** Report results with alternative bilateral exchange rates and 1-month, 3-month forward exchange rates (if available). Verify that safe haven result is not specific to the trade-weighted index.

---

## 4. MINOR COMMENTS

### Notation and Exposition

1. **Equation (1):** The simple return formula is standard but unconventional notation. Using $R_{i,[t,t+k]}$ to denote a return for event $i$ suggests the return depends on the event, but it actually depends on the post timestamp. Recommend clarifying: $R_{i}^{(k)}$ or similar to indicate the k-minute return following event $i$.

2. **Bad tick procedure:** The rolling median filter in Equation (2) is not standard notation. The paper should cite the original source (Barndorff-Nielsen et al. 2009 is cited) more explicitly and clarify whether the 2% threshold was chosen based on this paper or selected by the authors.

3. **Safe haven definition:** The paper defines safe havens as "uncorrelated or negatively correlated with equity returns during periods of market stress." This is imprecise. Safe havens should have *lower* correlation with equities during stress than during normal times. Simply reporting unconditional correlations on stress days doesn't establish this property.

4. **Multiple return windows:** The choice of 5, 15, 30, 60-minute windows appears ad-hoc. Why these specific durations? Justify the choices or show results are robust to alternative window selections. Consider whether 15-minute window (the paper's focus) has special properties.

### Data and Methods

1. **Table 1 summary statistics:** The classification table reports only counts, not characteristics. What is the distribution of coercive posts by category (trade, military, sanctions, etc.)? This breakdown is essential for understanding the composition of the treatment.

2. **News validation:** The paper mentions 35 article-tweet pairs but provides no detail. What was the search methodology exactly? Were searches automated or manual? What is the false positive rate (news articles incorrectly matched)? This 35-article sample is too small to validate classification accuracy for 1,485 posts.

3. **Figure visibility:** Figures 1, 2, 3 are referenced but not included in the provided LaTeX. The discussion references these figures extensively. Ensure all figures are high quality and axis labels are clear.

### Interpretation

1. **Market learning hypothesis:** The paper proposes that null effects reflect market learning that threats aren't implemented. This is speculative. Alternative explanations (offsetting content types, heterogeneous effects, confounding) are plausible. Present this as one hypothesis among several, not as the primary interpretation.

2. **Fiscal uncertainty mechanism:** The discussion of Treasury safe haven loss through fiscal policy uncertainty is post-hoc theorizing. Without direct evidence (e.g., correlation with fiscal policy uncertainty indices, or variation by content type), this remains speculative.

3. **Inflation expectations channel:** Similarly, the tariff-inflation channel is not directly tested. Tariff threats should correlate with inflation expectations if this mechanism operates. Report correlations between post content and subsequent inflation expectations (e.g., from survey data or option prices).

### Missing Analyses

1. **Heterogeneous effects by content type:** The paper classifies posts into five categories (trade, military, sanctions, diplomatic, institutional threats) but analyzes them in aggregate. Even with modest sample sizes, t-tests comparing returns across content types would provide useful information. If trade threats have different effects than military threats, combining them masks important heterogeneity.

2. **Placebo tests:** Create a placebo dataset of timestamps at random times (controlling for day-of-week, hour effects). Do placebo "events" show zero effects? This would validate that results reflect event study properties rather than data artifacts.

3. **Comparison to non-presidential social media:** The paper argues that presidential tweets differ because the president has policy authority. But do tweets from Treasury Secretary, Secretary of State, or Fed Chair move markets? Do tweets with similar coercive content from non-government figures move markets? Comparing to plausible counterfactuals would strengthen identification.

---

## SUMMARY TABLE: ISSUES TO ADDRESS

| Issue | Severity | Priority |
|-------|----------|----------|
| Measurement error in GPT classification, no validation | **MAJOR** | 1 |
| Identification/reverse causality not adequately addressed | **MAJOR** | 2 |
| Multiple testing without correction (safe haven tests) | **MAJOR** | 3 |
| Clustered standard errors not reported; time-series dependence ignored | **MAJOR** | 4 |
| Safe haven correlations based on weak baseline comparisons | **MAJOR** | 5 |
| Event study details under-specified (matching algorithm, exclusions) | MAJOR | 6 |
| Trump-specific findings generalizability limited; not acknowledged carefully | MAJOR | 7 |
| Dollar finding needs robustness: rolling correlations, controls for VIX | MAJOR | 8 |
| Heterogeneous effects by content type not analyzed | MINOR | 9 |
| Notation and econometric exposition could be clearer | MINOR | 10 |
| Post-hoc theorizing (fiscal uncertainty, inflation channels) not tested | MINOR | 11 |

---

## FINAL COMMENTS FOR AUTHOR

This paper addresses an important and timely question about how informal policy communication affects financial markets. The use of high-frequency data to identify market effects is methodologically sound in principle, and the finding that presidential rhetoric has null aggregate effects (despite moving individual events substantially) is interesting and challenges simplistic narratives about social media's market impact.

However, the paper has significant econometric shortcomings that prevent acceptance in its current form:

1. **The null finding may reflect measurement error rather than true effects.** Without validating the GPT classification, cannot distinguish between genuinely zero treatment effects and treatment error that biases effects toward zero.

2. **Identification is incomplete.** Timing is not sufficient to rule out reverse causality or simultaneity. The paper needs explicit instrumental variables, exogeneity tests, or restricted-sample comparisons.

3. **Statistical inference is incomplete.** Multiple testing corrections are inconsistently applied, and standard errors likely understate true uncertainty due to clustering and time-series dependence in high-frequency data.

4. **The Treasury safe haven finding lacks a proper baseline.** Comparing correlations on coercive tweet days without baseline correlations from other stress episodes makes it impossible to conclude Treasuries "lost" safe haven status specifically due to coercive tweets.

5. **Generalizability is limited and under-acknowledged.** The findings may reflect Trump-specific credibility dynamics and cannot be extrapolated beyond this unique context.

These are surmountable concerns. The paper would benefit from:
- Manual validation of classification on a 10% sample with inter-rater reliability reported
- Careful exploration of identification threats and restricted-sample comparisons
- Formal multiple testing corrections across all hypothesis tests
- Clustered and HAC standard errors
- Explicit baseline comparisons for safe haven analysis
- Transparent discussion of Trump-specific vs. generalizable findings

With these revisions, the paper could make a solid contribution to the econometrics and finance literatures. In its current form, however, the econometric concerns are too substantial for acceptance.