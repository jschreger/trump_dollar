I have carefully read the paper titled "Presidential Coercion and Safe Haven Assets: Evidence from Trump's Social Media Posts" by Jesse Schreger. Now I'll write a detailed referee report for the Quarterly Journal of Economics.

---

## DETAILED REFEREE REPORT
### Quarterly Journal of Economics

**PAPER**: "Presidential Coercion and Safe Haven Assets: Evidence from Trump's Social Media Posts"

**AUTHOR**: Jesse Schreger (Columbia Business School)

---

## 1. RECOMMENDATION

**REVISE & RESUBMIT** (with substantial revisions required)

**Justification**: This paper addresses an important and timely question about the market consequences of geoeconomic signaling and safe haven asset behavior during periods of policy uncertainty. The high-frequency methodology is novel and the empirical research design has genuine merit. The finding that Treasury safe haven behavior weakens during geoeconomic policy events while the dollar remains stable is genuinely interesting and contributes meaningfully to debates about reserve currency status and financial system resilience.

However, the paper has several significant limitations that prevent acceptance in its current form. Most critically, the null main finding (no aggregate market effect) is difficult to interpret given measurement concerns about the classification scheme, the possibility of endogenous tweet timing, and the lack of robustness checks. The safe haven findings, while more interesting, rely on daily data and correlational evidence that cannot cleanly distinguish between the proposed mechanisms. The paper would benefit from: (1) more rigorous validation of the LLM-based classification; (2) explicit robustness checks on core findings; (3) additional mechanisms testing the fiscal vs. inflation channels; (4) clearer temporal separation of effects across terms. With these revisions, this could be a strong contribution suitable for publication.

---

## 2. SUMMARY

This paper examines whether coercive presidential social media posts—threats of tariffs, sanctions, military action, or diplomatic ultimatums—systematically affect U.S. equity markets and whether traditional safe haven assets (Treasury bonds and the dollar) retain their protective properties during such events. Using 30,947 presidential posts from 2016-2026, the author identifies 1,485 coercive posts (4.8%) and matches them to minute-level SPY returns and daily Treasury yield/dollar movements.

The main finding is striking in its null result: coercive tweets generate no significant aggregate market reaction, with mean 15-minute returns of 0.005% (t = 0.89, p = 0.38). The return distribution is nearly symmetric (51% negative, 46% positive), suggesting the market has learned to efficiently process these signals. However, the paper's most important finding concerns asymmetric safe haven behavior: the dollar maintains its traditional negative correlation with equity returns (r = -0.163, p = 0.004), but Treasury yields show no significant relationship with equity returns on coercive tweet days (10Y: r = -0.060, p = 0.303). This divergence is novel and economically meaningful, suggesting that investors discriminate between different U.S. safe assets based on their exposure to domestically-originated policy risk.

The paper makes a substantive contribution to understanding what underpins safe asset status in an era of geopolitical competition, with practical implications for portfolio construction and investor risk management.

---

## 3. MAJOR CONCERNS

### Concern 1: Classification Methodology Validity and Measurement Error
**Problem**: The paper relies entirely on GPT-4o-mini to classify "coercive content" without adequate validation. The classification rate (4.8%) is reported as reasonable, but no independent audit is provided. The few concrete examples in Table 1 show substantial content diversity (trade threats, military threats, sanctions, diplomatic ultimatums), yet treatment as a single category assumes they all generate similar information content for markets. False positives (non-market-relevant posts classified as coercive) would bias toward null effects; false negatives would reduce power. The 35 news article validations mentioned (Section 2.3) represent only 2.4% of coercive posts and appear cherry-picked.

**Why this matters**: If measurement error is substantial and non-random, the null main result becomes uninterpretable. A 5% false positive rate among 1,485 posts means 74 irrelevant observations mixed with 1,411 true events—enough to substantively bias estimates downward. The paper provides no sensitivity analysis.

**Recommendation**: (1) Conduct stratified random sampling of ~100-150 coercive posts and have them manually coded independently by research assistants blind to the timing and market data. Report Cohen's kappa or similar agreement measures. (2) Disaggregate results by content category (trade threats vs. military threats vs. sanctions) to assess whether the null aggregate effect reflects offsetting category-specific effects or genuine null effects throughout. (3) Report results using two specifications: (a) GPT classification, (b) an alternative keyword-based classification that is more conservative. (4) Formally test whether false negatives (unclassified coercive posts) are correlated with market movements in a way that would bias results.

---

### Concern 2: Endogeneity and Reverse Causality
**Problem**: While the author acknowledges this limitation (Section 4, Discussion), the claim that "reverse causality seems implausible" for narrow high-frequency windows is overstated. A president observing intraday market weakness might post reassuring statements; conversely, a president concerned about complacency might post warning threats. More problematically for the paper's interpretation, presidential tweet timing may be deliberately strategic—tweets posted after market close or on weekends when markets cannot immediately react, tweets timed to precede major news, or tweets aimed at moving asset prices in particular directions. The paper notes that 40% of tweets occur outside trading hours but treats this as merely an information processing issue rather than a potential selection/endogeneity problem.

**Why this matters**: If tweet timing is endogenous to anticipated market movements or deliberately timed to minimize immediate market impact, then the null aggregate finding could reflect selection bias rather than market efficiency. A savvy political actor might tweet threats when they expect market movements anyway (to blame markets for the consequences) or avoid tweeting when expecting market upswings (to avoid credit-taking). The symmetric distribution of returns (51% negative, 46% positive) could reflect either market learning or deliberate timing.

**Recommendation**: (1) Conduct an explicit Granger causality test: do market returns/volatility in the hour before a tweet predict tweet posting? If so, report results separately for exogenously-timed tweets (e.g., tweets during sleep hours by calendar time or tweets announced to press in advance) vs. discretionary tweets. (2) Test whether tweets follow market sell-offs or precede them using vector autoregressions. (3) Report falsification tests using false event windows (e.g., does the same time-of-day window on non-tweet days show similar return patterns?).

---

### Concern 3: Limited Robustness on the Main Null Finding
**Problem**: The paper provides essentially no robustness checks on the core result that aggregate equity returns don't respond to coercive tweets. No alternative specifications, no sensitivity to data cleaning procedures, no tests of subsamples. For instance: (1) Do results change if you drop the 2019-2020 period when the trade war was actively escalating (when markets might have learned more)? (2) What if you focus only on trading-hours tweets to isolate immediate market reactions? (3) What about alternative market proxies (Russell 2000? Nasdaq? Individual sector ETFs like XLE for trade-sensitive stocks)? (4) Are results robust to different event window definitions (event windows could miss the true adjustment if markets respond over 2-3 minutes rather than 5+)? (5) How sensitive are results to the bad-tick filtering procedures described in Section 3.2?

**Why this matters**: Without robustness checks, a null result could reflect: true market efficiency, measurement error, inappropriate window definitions, or the specific sample composition. The reader cannot assess which explanation is correct. The paper would be stronger if it either: (a) presented evidence suggesting one explanation, or (b) acknowledged the ambiguity more explicitly.

**Recommendation**: Report the following robustness checks in the main paper or appendix: (1) Results separately for first term (2016-2021) and second term (2024-2026). Justify the choice of which term to emphasize if results differ substantially. (2) Results for trading-hours tweets only. (3) Results excluding the most volatile trading periods. (4) Sensitivity to event window definitions (3-minute, 10-minute windows as alternatives to 5/15/30/60). (5) Alternative market proxies (Russell 2000, sectors). (6) Results with and without the bad-tick filtering.

---

### Concern 4: Weak Identification of Safe Haven Mechanisms
**Problem**: While the finding that Treasury yields don't decline when equities fall on coercive tweet days is interesting, the paper tests this using daily correlations (N=300 days) rather than high-frequency data. This is a substantial step down in identification power. More problematically, three different mechanisms are proposed to explain the Treasury safe haven weakness (fiscal policy uncertainty, inflation expectations, dollar substitution), but no formal tests distinguish between them. The discussion of mechanisms in Section 4 is intellectually coherent but largely speculative. For instance:

- The fiscal channel predicts that long-duration bonds should show weaker safe haven behavior (which the data support), but this pattern could also arise from multiple other mechanisms.
- The inflation channel predicts yields should rise during tariff threats, but the paper provides no evidence on inflation expectations themselves (survey expectations, breakeven inflation rates, commodity prices).
- The dollar substitution hypothesis is qualitatively reasonable but not tested.

**Why this matters**: Without mechanism identification, the finding that Treasury yields show weakened safe haven behavior is primarily a stylized fact rather than a causal finding. It's valuable but limited in scope.

**Recommendation**: (1) Compute breakeven inflation rates (10-year nominal minus 10-year TIPS yields) on coercive tweet days and test whether these show different safe haven behavior than nominal yields. If the inflation channel dominates, breakeven inflation rates should NOT show safe haven behavior while real yields should (or vice versa). (2) Directly test the fiscal channel by examining whether coercive tweets related to specific trade wars (where tariff revenue consequences are clear) show different safe haven effects than military or diplomatic threats. (3) Test the dollar substitution hypothesis by examining whether dollar strength is negatively correlated with Treasury yield changes (if investors are substituting out of Treasuries into dollars, we'd expect this covariation). (4) Examine term structure slopes more carefully: if fiscal risk dominates, longer-maturity Treasuries should show weaker safe haven behavior, but if inflation dominates, the pattern should be more uniform across maturities.

---

### Concern 5: Alternative Explanation - Systematic Heterogeneity in Content Effect Sizes
**Problem**: The paper proposes that offsetting effects within the coercive category explain the null aggregate result. However, the disaggregation by content type (trade threats vs. military vs. sanctions, etc.) is impossible with current sample size constraints, which the author acknowledges. This means the paper cannot actually test whether heterogeneous effects explain the finding. More problematically, the paper doesn't report the full distribution of sample sizes by content type. Are 1,200+ of the 1,485 coercive posts trade threats? Or is it more balanced? If trade-related tweets comprise >80% of the sample and show null effects while other categories are rare, the paper should foreground this.

**Why this matters**: The explanation that "different types of coercive rhetoric may have opposite-signed effects" (Concern 3, p. 321) is reasonable but untested. A reader cannot assess whether this explanation is plausible without knowing the content composition.

**Recommendation**: (1) Create a data appendix table breaking down the 1,485 coercive posts by content category (trade threats, military threats, sanctions, diplomatic, institutional). (2) For each category, report separate event study results even if sample sizes are small (report confidence intervals to convey uncertainty). (3) If some categories have sufficient sample size (e.g., if 800+ are trade-related), test whether offsetting effects within trade-related subcategories (tariff increases vs. decreases? threats vs. confirmations?) explain aggregate null effects. (4) Test whether content heterogeneity correlates with return asymmetry across observations.

---

### Concern 6: Data Quality and High-Frequency Measurement Issues
**Problem**: High-frequency financial data are notoriously noisy. While the paper implements standard data cleaning (rolling median filter, outlier exclusion), several concerns remain: (1) The matching algorithm requires the nearest price bar to fall within a 2-minute tolerance window. What happens to ~13% of posts (those that don't match)? Are these systematically different? (2) For posts occurring during market closure, matching to the next trading session's opening introduces a multi-hour gap plus overnight information aggregation. This makes identification nearly impossible for the ~40% of tweets occurring outside trading hours. (3) The paper applies window-specific return thresholds (±2% for 5-min, ±8% for 15-min, ±10% for 30-min, ±12% for 60-min) but doesn't report how many observations are trimmed in each case or analyze whether trimmed observations have systematic characteristics.

**Why this matters**: Data quality directly affects inference. If posts with matching failures or off-hours timing have different market effects than trading-hour posts, the sample composition could bias results. The ~13% matching failure rate and the treatment of off-hours tweets need transparent reporting and sensitivity testing.

**Recommendation**: (1) Create a data appendix table showing: total coercive posts (1,485), posts with matched price data (current N=598 for 15-min window), posts excluded due to matching failure, posts on non-trading days, and posts trimmed due to outlier filtering. Break this down by trading session (regular hours, pre-market, after-hours). (2) Report results separately for trading-hours tweets only (where identification is cleanest) vs. all tweets. (3) For posts matched to next-day opening, analyze separately or exclude as a robustness check. (4) Report the number of observations trimmed by window and their characteristics.

---

### Concern 7: Limited Discussion of Alternative Interpretations of Safe Haven Results
**Problem**: The paper interprets weakened Treasury safe haven behavior as evidence that "policy uncertainty may have undermined the traditional safe haven role" (abstract). However, other interpretations exist: (1) The relationship could be an artifact of the specific sample composition and non-generalizable to other periods. (2) The correlation could be driven by a handful of extreme events. (3) The safe haven relationship could have changed for reasons unrelated to geoeconomic signaling (e.g., Fed balance sheet dynamics, changes in Treasury market structure, global supply-demand shifts). The paper does not discuss whether the safe haven correlation on coercive tweet days is significantly different from the safe haven correlation on randomly-selected non-coercive days or from the pre-Trump period. Without this comparison, it's unclear whether the finding reflects a genuine shift in Treasury behavior or merely sampling variation.

**Why this matters**: A correlation of r = -0.060 with p = 0.303 is weak and statistically insignificant. The magnitude is substantially smaller than the dollar correlation (r = -0.163, p = 0.004). Without a comparison to a control group of non-coercive days, readers cannot assess whether this finding is novel or merely reflects historical patterns.

**Recommendation**: (1) Compute the Treasury-SPY correlation on a random sample of 300 non-coercive-tweet days and test whether the correlation on coercive-tweet days is significantly different. This provides clean evidence that coercive tweets specifically affect the relationship. (2) Compute rolling correlations over the full sample period to assess whether the safe haven relationship has trended downward over time (independent of coercive tweets). (3) Conduct a formal test comparing the correlation on coercive tweet days to the correlation during the Obama administration (as a historical control). (4) Include confidence intervals around the correlations, not just point estimates and p-values.

---

## 4. MINOR COMMENTS

1. **Abstract clarity**: The abstract claims a "striking asymmetry" but the safe haven correlations (r = -0.163 for dollar, r = -0.060 for 10Y Treasury) show the dollar effect is ~2.7x larger but still modest in absolute terms. Consider tempering language or providing effect size magnitudes in the abstract.

2. **Figure 1 caption**: The caption (p. 235) is extremely lengthy. While comprehensive, it may be clearer to move much of this to a footnote or appendix and keep the main caption concise. Same issue with other figure captions.

3. **Classification definition**: The definition of coercive content (p. 109) spans five categories (trade threats, military threats, sanctions, diplomatic ultimatums, institutional challenges) but provides only brief descriptions. A few representative examples of each category would clarify the scheme. Provide sample tweets for each category in an appendix.

4. **Missing detail on GPT-4o-mini**: How was the model prompted? Were multiple prompts tested? How many times was each post classified, and were there disagreements? What was the inter-rater reliability with human coders? These details are crucial for reproducibility.

5. **Table 1 (classification summary)**: Interesting that the coercive rate is higher in the second term (8.4%) than the first (4.3%). The paper notes this reflects "intensified trade policy rhetoric" but doesn't explore whether this compositional shift explains result differences between terms. Did you test whether results differ significantly by term? If so, report prominently.

6. **Data quality (Section 3.2)**: The rolling median filter (Equation 2) uses ±5 bars for the rolling window. Why 11 bars? Was this parameter sensitivity-tested? Similarly, the 2% deviation threshold is arbitrary. Report how results change with different window widths and thresholds.

7. **Return window selection**: The choice of 5/15/30/60-minute windows is standard but not necessarily optimal. Did you experiment with other windows (e.g., 2-minute, 3-minute, 10-minute)? If yes, report in appendix. If no, acknowledge as a limitation.

8. **Figure 2 distribution**: The histogram shows returns are "approximately symmetric" but the exact percentages are 51.2% negative, 45.8% positive, 3.0% zero. This is not quite symmetric (51.2 vs. 45.8 = 5.4 percentage point difference). Is this difference statistically significant? A formal symmetry test (e.g., signed rank test) would strengthen claims.

9. **Bonferroni correction**: The paper applies a Bonferroni correction (α_adjusted = 0.0125) for four windows. This is conservative and appropriate, but mention that results remain non-significant even without correction (all p > 0.08). This shows robustness to multiple testing adjustment choices.

10. **Safe haven definition**: The paper relies on Baur & Lucey (2010) definition of safe haven as assets with "uncorrelated or negatively correlated with equity returns during periods of market stress." However, the paper doesn't explicitly define market stress on coercive tweet days. Is a "coercive tweet day" automatically a stress period? A day is marked as coercive if it contains any coercive post; some such days may have other information driving strong equity movements. Consider using realized volatility or equity drawdowns to identify stress periods more explicitly.

11. **Illustration events (Table 2)**: The volume ratios are extraordinary (2,776x normal for Dec 31, 2019?). These likely reflect data anomalies or illiquidity. Discuss whether these extreme observations should concern readers about data quality. Are these included in the main analysis?

12. **Discussion section length**: The Discussion (Section 4) is ~7,500 words—quite lengthy. While it's intellectually substantive, consider whether some subsections (e.g., "Implications for Policymakers" or "Historical Precedents") could be moved to an appendix or condensed.

13. **Writing clarity**: Generally excellent, but some passages are dense. For example, the three-paragraph explanation of safe haven mechanisms (fiscal, inflation, substitution) in the Discussion would benefit from subheadings for each mechanism to improve readability.

14. **Limitations discussion**: While Section 4 (Discussion) acknowledges several limitations (endogeneity, measurement error, external validity, data quality), these could be elevated and discussed more prominently earlier in the paper rather than buried in the Discussion. Consider a dedicated "Limitations" subsection in the main methodology or findings sections.

15. **Missing comparison to EPU index**: The paper cites Baker et al. (2016) Economic Policy Uncertainty index but doesn't compare results to this existing measure. Do coercive tweets correlate with EPU spikes? Do results differ if you use EPU-identified policy uncertainty events vs. tweet-identified events? This would validate the novel identification approach.

---

## SUMMARY OF REQUIRED REVISIONS

To improve the paper to acceptance standards, prioritize:

1. **Essential**: Validate the LLM classification scheme with independent manual coding (50-100 posts). Report inter-rater agreement.

2. **Essential**: Disaggregate results by content category (trade vs. military vs. sanctions) to assess heterogeneity and test whether offsetting effects explain nulls.

3. **Essential**: Provide robustness checks on the main null result (first vs. second term, trading vs. off-hours, alternative windows, alternative market proxies).

4. **Essential**: Compare safe haven correlations on coercive tweet days to control days (non-coercive) to establish that the effect is specific to coercive tweets.

5. **Important**: Test mechanisms driving Treasury safe haven weakness (breakeven inflation analysis, fiscal pressure tests, term structure decomposition).

6. **Important**: Address endogeneity through Granger causality tests and falsification checks.

7. **Important**: Create detailed data appendix showing post composition, sample construction, and matching procedures with transparency on exclusions.

---

## FINAL ASSESSMENT

This paper tackles an important, timely question about policy uncertainty and financial markets with novel high-frequency data and an interesting empirical finding about divergent safe haven behavior. The intellectual contribution is real. However, the paper requires substantial additional work on robustness, validity, and mechanism identification before it meets the standards of the Quarterly Journal of Economics. The null main finding is difficult to interpret without addressing measurement and endogeneity concerns, and the safe haven findings would benefit from stronger causal evidence. With the revisions outlined above, this paper could make a meaningful contribution to our understanding of how political communication and policy uncertainty affect financial markets and safe asset demand.