Now I'll write a detailed referee report for this paper submitted to the Journal of International Economics.

---

## DETAILED REFEREE REPORT
### Journal of International Economics

**Paper Title:** Presidential Coercion and Safe Haven Assets: Evidence from Trump's Social Media Posts

**Author:** Jesse Schreger, Columbia Business School

---

### 1. RECOMMENDATION: REVISE & RESUBMIT

**Justification:** This paper addresses an important and timely topic at the intersection of geoeconomics, political uncertainty, and safe asset demand. The high-frequency methodology and novel dataset of 1,485 coercive presidential posts are genuine contributions. The central finding—divergent safe haven behavior between the dollar and Treasury securities during policy uncertainty episodes—is striking and potentially significant for international finance. However, the paper has substantial limitations that prevent acceptance in its current form. The null aggregate market effect finding, while interesting, is incompletely explained, and the Treasury safe haven anomaly needs more rigorous investigation before accepting the proposed mechanisms. The paper would benefit from deeper engagement with the international finance literature, more careful treatment of alternative explanations, and additional robustness checks. With substantial revisions addressing the major concerns below, this could be a strong contribution to JIE.

---

### 2. SUMMARY

This paper examines market reactions to coercive presidential social media posts during the Trump presidency, with particular focus on whether U.S. safe haven assets (Treasuries and the dollar) maintain their protective properties during policy-induced volatility. Using a dataset of 30,947 presidential posts classified via GPT-4o-mini, the authors identify 1,485 (4.8%) containing coercive content (trade threats, tariff announcements, sanctions, military threats, diplomatic ultimatums). Matching these posts to minute-level SPY returns, the authors find three main results: (1) no significant aggregate market effect from coercive tweets (mean 15-minute return of 0.005%, t = 0.89); (2) the dollar maintains its safe haven role (correlation with equity returns = -0.163, p = 0.004); and (3) Treasury yields show weakened safe haven behavior (10-year yield correlation = -0.060, p = 0.303). The authors interpret these findings as evidence of market learning and propose multiple mechanisms explaining the dollar-Treasury divergence: fiscal policy uncertainty, tariff-driven inflation expectations, and differential exposure to U.S. policy risk.

---

### 3. MAJOR CONCERNS

#### **Concern 1: The Null Aggregate Effect Requires Substantially More Investigation**

**Why it's a problem:** The paper's central claim—that coercive tweets have no systematic market impact—rests on economically small point estimates across all windows. However, this finding is presented with insufficient scrutiny of its magnitude and implications. The authors document individual events generating 1-1.5% instantaneous returns and volume spikes of 7-34x normal levels, yet claim the aggregate effect is null. While the symmetric return distribution explanation is plausible, the paper does not adequately test or validate it.

The statement that "markets have learned to discount routine threats" is presented as interpretation rather than tested hypothesis. The paper lacks formal tests comparing early vs. late periods to quantify credibility depreciation. The claim that heterogeneous content produces offsetting effects is asserted but not investigated empirically—no breakdown by content type (trade threats vs. military threats vs. sanctions) is provided despite acknowledging sample size sufficiency might be achievable.

For a journal that values contributions to understanding international finance and capital flows, a null result requires greater evidentiary burden. If markets truly ignore presidential coercive rhetoric, this is a major finding—but the evidence should be bulletproof.

**How to address it:**
- Implement formal time-series tests comparing market responses across the first half and second half of each term to quantify credibility depreciation
- Disaggregate analysis by content type and provide power analysis for content-specific regressions
- Investigate whether the null result varies by target country (China vs. Iran vs. Mexico, etc.), as different targets may have different market implications
- Analyze separately posts during vs. outside trading hours and test whether information processing differs
- Implement state-dependent event study methodology, testing whether responses differ conditional on prior volatility or market conditions
- Consider whether the symmetric distribution of returns might reflect measurement error or specification issues rather than true market learning

#### **Concern 2: The Treasury Safe Haven Finding Lacks Sufficient Mechanistic Analysis**

**Why it's a problem:** The paper's most important finding is the divergence between dollar and Treasury safe haven behavior, yet the explanation section presents four partially overlapping mechanisms (fiscal uncertainty, inflation expectations, dollar substitution, historical precedents) without clearly identifying which is dominant or testing their relative contributions. The correlations reported are often weak (10-year yield: -0.060, p = 0.303), and the paper does not establish whether this represents a meaningful deterioration from normal levels or within-sample noise.

Critical missing comparisons: How do these correlations compare to other stress episodes (post-2008 financial crisis, COVID-19, European sovereign debt crisis)? The paper mentions historical precedents but never quantifies how Treasury safe haven behavior in this period compares quantitatively to those episodes. This is essential for assessing whether geoeconomic policy uncertainty genuinely impairs Treasury safe haven status or whether the observed correlations are unremarkable. The claim that this is a "novel" form of safe haven impairment lacks this essential comparative evidence.

The fiscal policy channel is underdeveloped. The paper notes that tariff impacts on revenues are "ambiguous" in direct effect but "unambiguously negative" for broader economic activity—but provides no quantitative analysis of the magnitude of fiscal risk signaled by coercive rhetoric. How much do implied deficits change based on tariff threats? Treasury investors should theoretically incorporate these effects, but the paper does not estimate the fiscal implications of the coercive tweets in its sample.

The inflation expectations mechanism relies on the Fisher equation but does not decompose observed yield changes into real rate and inflation premium components. Real yield data (TIPS) would directly test this mechanism.

**How to address it:**
- Compute safe haven correlations for the same Treasury yields during non-coercive tweet days and formally test whether correlations differ significantly
- Obtain historical safe haven correlation estimates during prior major uncertainty episodes (2008 crisis, European debt crisis, COVID-19) and provide quantitative comparison
- Quantify fiscal implications of major coercive tweets: estimate implied tariff revenue changes and spending implications for budget deficits
- Decompose 10-year nominal yield changes into real yields (using TIPS) and inflation expectations using available decomposition methods
- Use target-country analysis: examine whether Treasury yields behave differently on days with China tariff threats vs. other types of threats
- Model time-variation in safe haven correlations using rolling windows to establish whether the correlation genuinely weakens during high-coercion periods

#### **Concern 3: Incomplete Engagement with International Finance Literature on Safe Assets and Dollar Status**

**Why it's a problem:** The paper situates itself within the safe assets literature but misses key dimensions that should inform interpretation. The Maggiori et al. (2020) framework emphasizes that dominant currency status emerges from goods trade, financial intermediation, and safe asset demand. The paper documents one potential crack in U.S. safe asset provision but does not adequately connect to the recent literature on "de-dollarization" concerns, reserve currency competition, and the foundations of dollar hegemony.

Specific gaps:
- No discussion of how Treasury safe haven impairment might affect the dollar's reserve currency role differently than it affects Treasury demand (the mechanism for transmission is unclear)
- Missing engagement with literature on convenience yields and why investors hold Treasuries despite expected negative real returns (Krishnamurthy & Vissing-Jorgensen, He et al.). How does policy uncertainty affect these convenience services?
- No analysis of whether foreign vs. domestic investors show different response patterns to coercive tweets, which would be crucial for assessing implications for reserve currency demand
- The paper mentions Caballero & Krishnamurthy's asset shortage framework but doesn't analyze whether policy uncertainty might push emerging market capital away from the U.S., reducing Treasury demand
- Missing discussion of how U.S. geoeconomic coercion might create incentives for alternative arrangements (bilateral currency swaps, new currency blocs, CIPS), which have become increasingly prominent in international finance

**How to address it:**
- Add analysis of foreign ownership of Treasuries around coercive tweet events to assess whether flight-to-safety operates differently for foreign investors
- Explicitly model how policy uncertainty affects convenience services that support Treasury demand relative to baseline safe haven demand
- Add section on broader implications for reserve currency competition and de-dollarization pressures (Eichengreen's concerns about weaponization of financial infrastructure)
- Compare dollar strength data to Treasury demand data separately to clarify why these move differently
- Discuss potential mechanisms through which geoeconomic coercion might incentivize institutional changes (reserve currency diversification, currency bloc formation)

#### **Concern 4: Classification Methodology Requires Substantial Validation**

**Why it's a problem:** The identification of coercive content relies entirely on GPT-4o-mini classification with no independent validation. The paper mentions "validation against contemporaneous news coverage" but provides minimal evidence: only 35 article-tweet pairs are documented in the news validation dataset (from 1,485 total coercive posts, suggesting roughly 2.4% of classification is actually validated against external sources). This is insufficient for validating a classification scheme that drives all subsequent analysis.

The definition of "coercive" is broad enough to include ambiguous cases. Trade-related criticism (without explicit threats), speculative discussion of hypothetical actions, and escalatory rhetoric may blur into coercive content. The paper acknowledges potential false positives and false negatives but dismisses these concerns without quantification. What is the false positive rate? The false negative rate? The GPT model was not fine-tuned on Trump's corpus, so generalization to this specific speaker and context is uncertain.

The taxonomy conflates quite different phenomena (trade threats vs. military threats vs. sanctions vs. diplomatic ultimatums). The finding of null aggregate effects would be much more interpretable if we understood effects separately for each category. But power constraints from 4.8% coercive rate prevent this—a fact acknowledged but not addressed.

**How to address it:**
- Implement human coding of a random stratified sample of 200-300 posts across coercive and non-coercive categories and report inter-coder agreement statistics
- Compare GPT classification results to simple keyword-based approaches to establish that classification adds value
- Report false positive and false negative estimates from manual validation
- Provide breakdown of coercive content by category (trade, military, sanctions, diplomatic, institutional) with summary statistics
- If sample sizes permit, provide separate event study results for largest subcategories
- Consider alternative classification approaches (ensemble methods, rule-based) and discuss robustness
- For papers with borderline classifications, document the GPT model's confidence scores and analyze separately

#### **Concern 5: External Validity and Generalizability Are Severely Limited but Not Adequately Acknowledged**

**Why it's a problem:** The paper correctly notes that Trump's use of social media is unique and the findings may not generalize, but then proceeds to draw broad implications about political uncertainty, market learning, and safe asset status without sufficiently caveating these conclusions. The president-specific effects are enormous: this is not just one unusual president, but specifically the exceptional Twitter use combined with willingness to deviate from policy norms combined with a particular rhetorical style. The paper provides no evidence about:

- Whether these patterns emerge for other presidents (Biden's more measured communication might generate more reliable responses)
- Whether these patterns emerge in other countries (do Japanese PM tweets about China move markets differently?)
- Whether these patterns generalize to other forms of policymaker communication (Fed statements, Treasury Secretary comments)
- How institutional investors' interpretation of tweets might differ from general market response (do hedge funds, CIOs respond differently?)

The claim that markets have "learned to discount routine threats" may simply reflect Trump-specific learning about Trump's credibility, not a general principle of market learning about policy communication. The paper's findings could be entirely specific to this president and this epoch of social media use.

**How to address it:**
- More clearly segregate Trump-specific findings from general implications about political uncertainty and markets
- Add explicit language throughout that findings should be extrapolated cautiously beyond the Trump era
- Provide robustness check: analyze whether academic/research institutions' interpretations of these events align with market interpretations (if available)
- Discuss how findings might differ under more institutional/formal policy communication
- Consider brief mention of preliminary analysis of Biden-era data (if available) to suggest whether learning generalizes

#### **Concern 6: Methodological Issues with Daily Safe Haven Analysis Deserve More Discussion**

**Why it's a problem:** The paper employs high-frequency analysis for aggregate equity returns but daily data for safe haven analysis. This methodological shift is justified ("less subject to microstructure effects") but creates interpretive challenges. Safe haven behavior should theoretically operate continuously at all frequencies. The use of daily data obscures the timing of flight-to-safety relative to the shock, introduces substantial lag between the event (coercive tweet) and the market response measurement, and prevents tests of whether Treasury safe haven behavior differs at different frequencies than dollar safe haven behavior.

Additionally, matching daily Treasury yields and daily SPY returns to daily coercive tweet indicators (presumably binary: coercive tweet posted that day or not) is a weak way to link the specific shock to the asset response. If a coercive tweet posted at 8 AM triggers market responses that persist throughout the day, the daily correlation methodology should capture this—but it does not distinguish between tweets' immediate impact and slow-moving expectations effects.

The paper does not report the number of days with zero coercive tweets (which must be substantial given 4.8% rate) or analyze whether the sample is representative of general market conditions.

**How to address it:**
- Provide intraday analysis of Treasury yields if available (even daily Treasury auction or continuously-quoted bond data during trading hours)
- Compare aggregate daily results to results constructed by matching specific tweet timestamps to the next available Treasury quote/yield data point
- Conduct formal analysis of whether results differ for tweets posted during vs. outside trading hours
- Analyze whether the safe haven correlation is stable across the term structure (current analysis shows monotonic deterioration across maturities, but doesn't test whether this reflects a genuine pattern)
- Report explicitly: on how many days were no coercive tweets posted vs. coercive tweets posted (impact on N=300)

#### **Concern 7: Alternative Interpretations of the Dollar-Treasury Divergence Require More Rigorous Testing**

**Why it's a problem:** The paper proposes that investors rationally discriminate between dollar and Treasury exposure based on their differential exposure to U.S. policy risk. This is plausible but the evidence supporting it over alternatives is mixed. Several untested alternatives warrant investigation:

- **Compositional shifts in Treasury buyers:** If foreign central banks reduce Treasury purchases in response to U.S. geoeconomic coercion while domestic investors maintain demand, the composition of demand shifts but average price effects might be muted. The paper doesn't analyze whether foreign vs. domestic investors show different responses.

- **Liquidity vs. safety:** Treasury market liquidity is sensitive to risk appetite (bid-ask spreads widen during stress). If geoeconomic uncertainty reduces Treasury demand for safety reasons but increases demand for liquidity reasons (flight-to-liquidity rather than flight-to-quality), net effects might be small.

- **Monetary policy expectations:** Presidents who threaten tariffs and engage in coercive rhetoric may signal inflation concerns, prompting expectations that the Federal Reserve will tighten. Anticipated future tightening reduces current Treasury prices exactly when flight-to-quality should increase them. This "expectations offset" mechanism might explain why Treasury safe haven behavior is muted.

- **Information effect vs. risk premium effect:** Central bank communication research distinguishes between information effects (market learns about future policy) and risk premium effects. Coercive presidential tweets might primarily move markets through information channels while not changing the fundamental risk premium for equities vs. bonds.

**How to address it:**
- Analyze separately: domestic vs. foreign ownership data for Treasuries (if available through surveys or custody data)
- Compute bid-ask spread changes in Treasury markets on coercive tweet days to test liquidity vs. safety mechanism
- Decompose yield changes into real yield and inflation expectations components using TIPS-nominal spread or inflation swaps
- Compare Fed fund futures on coercive tweet days to assess whether inflation/tightening expectations change
- Formally test information effect vs. risk premium effect using option prices or dispersion in inflation expectations

---

### 4. MINOR COMMENTS

1. **Literature Coverage on Geoeconomics:** The geoeconomics citations are contemporary (Clayton et al. 2023, 2025) and appropriate, but the paper could engage more deeply with the IPE/IR literature on economic statecraft. Helpman & Lohmann on lobbying, Lohmann on signaling, Schattschneider on trade politics provide theoretical foundations for understanding when coercive rhetoric translates to policy action.

2. **News Validation Dataset:** The 35 article-tweet pairs (mentioned in Section 2.3) are introduced but never analyzed. What percentage of coercive tweets appear in news coverage attributing market moves to them? What percentage of news stories about market moves mention presidential tweets? This would help assess selection effects in the journalistic record.

3. **Bin-Packing Issues:** The 15-minute window is arbitrary. Could you provide robustness to alternative windows (10-minute, 20-minute) and discuss whether results are sensitive to the chosen window?

4. **Bad Tick Procedures:** The procedure identifies 65 bad ticks (0.013% of observations) and uses a 2% rolling median threshold. Is this the Barndorff-Nielsen et al. recommendation? Could you justify this threshold choice and provide sensitivity to alternatives?

5. **Post Timing:** The paper notes 40% of tweets occur outside trading hours but does not systematically analyze whether this timing affects results. Pre-market tweets should be matchable to pre-market returns. After-hours tweets should be matchable to next-session opening returns. A formal pre/post/after-hours analysis would strengthen the interpretation.

6. **Content Analysis:** The paper would benefit from simple content analysis: What percentage of coercive tweets target China? Iran? Mexico? Other targets? Do threats against different targets generate different market responses? This would help assess whether the null aggregate result reflects offsetting effects.

7. **Market Reaction Metrics:** The paper focuses on returns but not volatility. Does implied volatility (VIX) spike on coercive tweets? Do FOMC volatility surprises differ on coercive tweet days? Volatility may respond even if mean returns don't.

8. **Temporal Stability:** Are results stable across both Trump terms? The second term shows higher coercive rate (8.4% vs. 4.3%) and different market environment. Formal tests of equality of coefficients across terms would strengthen the analysis.

9. **Confounding Events:** How many coercive tweets occur on days with significant macroeconomic data releases (jobs reports, CPI, Fed decisions)? Are results robust to excluding these high-information days?

10. **Discussion of Mechanisms:** The interpretation section (Section 4) is lengthy and speculative. The paper would benefit from moving some of these mechanisms into testable hypotheses in the empirical section rather than post-hoc interpretation.

11. **Policy Implications Overstatement:** The policymaker implications section (page 14) ventures into normative territory that exceeds what the data warrant. Be more cautious about what these findings actually imply for optimal policy.

12. **Writing Quality:** Generally strong, but some passages are verbose. The multiple paragraphs of interpretation in Section 4 could be condensed. Some technical details (e.g., the rolling median formula) could be relegated to appendix.

13. **Figure Quality:** Figures are referenced but I cannot verify their quality. Ensure figures clearly communicate main findings and have legible fonts/colors.

14. **Missing Appendix:** The paper appears to lack an appendix. Consider providing: (1) sample classification outputs from GPT model showing reasoning, (2) list of top-coded coercive tweets, (3) details on news validation methodology, (4) alternative specifications/robustness checks, (5) full classification statistics by category.

---

### 5. SUMMARY OF RECOMMENDATIONS

**For Acceptance:**

The paper needs to substantially strengthen its treatment of the Treasury safe haven anomaly through comparative historical analysis, decomposition of yield changes, and analysis of potential alternative mechanisms. The null aggregate market effect needs more rigorous investigation through formal testing of alternative explanations (time-variation, content heterogeneity, information processing by timing). Classification methodology requires independent human validation. International finance implications need more careful connection to the literature on reserve currency demand and de-dollarization. External validity limitations must be more prominently acknowledged throughout.

**Likely Impact if Accepted:**

If addressed, this paper would make three contributions to JIE: (1) methodological—demonstrating how high-frequency data can illuminate market responses to informal policy communication; (2) substantive—identifying divergence between dollar and Treasury safe haven behavior during policy uncertainty episodes; (3) policy-relevant—documenting market learning about political communication. The findings would interest researchers working on political uncertainty, safe assets, reserve currency economics, and geoeconomics.

**Timeline:**

Expect a substantial revision request. Budget 4-6 months for implementing these changes, particularly the comparative historical safe haven analysis and further validation of classification methodology.