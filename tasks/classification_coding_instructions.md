# Classification Validation Coding Instructions

## Overview

This document provides instructions for human coders validating the GPT-4o-mini classification of Trump social media posts as "coercive" or "non-coercive." The validation sample contains 200 randomly selected posts (100 classified as coercive, 100 as non-coercive) stratified across the first term (2016-2021) and second term (2024-present).

## Purpose

The goal is to assess the accuracy of the automated classification by comparing human judgments to the GPT-4o-mini classifications. This validation addresses referee concerns about relying solely on automated classification without independent validation.

---

## Definition of Coercive Content

A post is classified as **COERCIVE** if it contains language that:

1. **Threatens or pressures foreign nations, governments, or international entities**
2. **Implies negative consequences** (economic, military, diplomatic) for non-compliance
3. **Constitutes economic statecraft** (using economic tools for foreign policy leverage)

The key distinguishing feature is that the content is **directed at foreign actors** and involves **explicit or implicit threats of consequences**.

---

## Categories of Coercive Content

### 1. Trade/Tariff Threats

Posts that threaten tariffs, trade restrictions, or economic penalties against foreign countries.

**Clear Coercive Examples:**
- "The United States has been losing, for many years, 600 to 800 Billion Dollars a year on Trade. With China we lose 500 Billion Dollars. Sorry, we're not going to be doing that anymore!"
- "Tariffs on Steel and Aluminum will only come off if new & fair NAFTA agreement is signed."
- "The meeting next week with China will be a very difficult one in that we can no longer have massive trade deficits..."

**Key indicators:** References to tariffs, trade deficits, trade negotiations with specific countries, threats to impose or maintain economic penalties.

### 2. Military Threats

Posts that threaten military action or imply military consequences against foreign nations.

**Clear Coercive Examples:**
- "Military solutions are now fully in place, locked and loaded, should North Korea act unwisely. Hopefully Kim Jong Un will find another path!"
- "If Iran shots and violently kills peaceful protesters, which is their custom, the United States of America will come to their rescue. We are locked and loaded and ready to go."

**Key indicators:** References to military readiness, "locked and loaded," threats of force, warnings of military consequences.

### 3. Sanctions Threats

Posts that threaten sanctions or other punitive measures against foreign entities.

**Clear Coercive Examples:**
- Posts threatening to impose sanctions on countries that don't comply with U.S. demands
- Posts warning of consequences for countries that violate agreements

**Key indicators:** References to sanctions, penalties, restrictions, punishment of foreign actors.

### 4. Diplomatic Threats/Ultimatums

Posts that threaten to withdraw from international agreements, alliances, or diplomatic arrangements.

**Clear Coercive Examples:**
- Threats to withdraw from NATO if allies don't pay more
- Ultimatums about changing terms of international agreements

**Key indicators:** Withdrawal threats, demands for compliance from allies, ultimatums with deadlines.

### 5. Institutional/Alliance Coercion

Posts that pressure international institutions or allied nations to comply with U.S. demands.

**Clear Coercive Examples:**
- Posts demanding NATO allies increase defense spending with implied consequences
- Posts criticizing international organizations with threats of reduced participation

**Key indicators:** Demands on allies, criticism of international institutions with implied withdrawal or reduced cooperation.

---

## Non-Coercive Content

A post is classified as **NOT COERCIVE** if it:

### 1. Discusses Domestic Policy
- Tax policy, healthcare, immigration policy (when discussing domestic enforcement)
- Domestic economic achievements or goals
- Example: "The White House is running very smoothly despite phony Witch Hunts etc. There is great Energy and unending Stamina, both necessary to get things done."

### 2. Contains Campaign/Political Rhetoric
- Attacks on political opponents (Democrats, media)
- Campaign messaging and rally announcements
- Example: "Nervous Nancy's unhinged meltdown!"
- Example: "Going to Louisiana on Friday night for a big Republican Rally."

### 3. Offers General Commentary
- Personal opinions not directed at foreign actors
- Congratulations, acknowledgments, thank you messages
- Example: "Congratulations to author Nick Adams on the publication of your new book..."

### 4. Retweets Without Added Coercive Content
- Retweets of news or other accounts without adding threatening language
- Example: "RT @CPAC: CPAC Live: A Conversation with Matt Schlapp..."

### 5. Reports on Foreign Relations Without Threats
- Factual statements about international meetings or relationships
- Praise for foreign leaders without threats to others
- Discussion of ongoing negotiations without threats

---

## Borderline Cases and Guidance

### Case 1: Aggressive Language Without Foreign Target

**Example:** "Schumer & the Democrats are hurting our Country. Senate Republicans must take BOLD ACTION!"

**Classification:** NOT COERCIVE - This targets domestic political opponents, not foreign actors.

### Case 2: Foreign Policy Discussion Without Explicit Threat

**Example:** "I appreciate that Israel has temporarily stopped the bombing in order to give the Hostage release and Peace Deal a chance to be completed."

**Classification:** Consider the full context. If the post continues with threats of consequences ("or else all bets will be off"), it IS coercive. If it's purely descriptive, it is NOT coercive.

### Case 3: Retweets of Coercive Content

**Example:** "RT @BuckSexton: This isn't going to stop until the good guys are willing to use overwhelming force against the bad guys"

**Classification:** If the retweet is from an official government account or the retweeted content explicitly threatens foreign actors, classify as COERCIVE. If it's general political commentary or from a non-official source discussing domestic issues, classify as NOT COERCIVE.

### Case 4: Economic Policy with Foreign Implications

**Example:** "Interest Rates should be lowered, something which would go hand in hand with upcoming Tariffs!!!"

**Classification:** COERCIVE if the tariff reference implies pressure on foreign nations. Look for whether the post is primarily about domestic monetary policy (NOT coercive) or foreign trade pressure (COERCIVE).

### Case 5: Links to News Articles

**Example:** "https://www.foxbusiness.com/economy/uaw-praises-trumps-25-tariff-auto-imports-victory-autoworkers"

**Classification:** If the link title/content clearly indicates coercive trade policy (tariffs, trade restrictions), classify as COERCIVE. If uncertain, consider the surrounding text for context.

### Case 6: Implicit vs. Explicit Threats

Posts may be coercive even without explicit threat language if the implication is clear.

**Implicit Coercion Example:** "Why is America subsidizing Canada by $200 Billion Dollars a year, in addition to giving them FREE Military Protection, and many other things?"

This implies the U.S. could withdraw these benefits, making it COERCIVE even without explicit "or else" language.

---

## Coding Instructions

### Step 1: Read Each Post Carefully
Read the entire text of the post, including any quoted content or context that may be cut off.

### Step 2: Identify the Target
- Is the post directed at a foreign nation, government, leader, or international entity?
- If the target is purely domestic (U.S. politicians, media, domestic groups), classify as NOT COERCIVE.

### Step 3: Identify Threat or Pressure
- Does the post threaten consequences (economic, military, diplomatic)?
- Does it pressure foreign actors to change behavior?
- Does it imply negative outcomes for non-compliance?

### Step 4: Make Your Classification
- Enter "1" in the human_coder column for COERCIVE
- Enter "0" in the human_coder column for NOT COERCIVE

### Step 5: Document Uncertainty
If you are uncertain about a classification:
- Make your best judgment
- Note your reasoning in the "notes" column
- Flag borderline cases for discussion

---

## Coding Format

In the validation spreadsheet (`validation_sample.csv`):

| Column | Description |
|--------|-------------|
| post_id | Unique identifier for the post |
| timestamp | Date and time of the post |
| term | Presidential term (first_term or second_term) |
| text | Full text of the post |
| gpt_classification | GPT-4o-mini classification (True = coercive, False = not coercive) |
| human_coder_1 | Your classification (1 = coercive, 0 = not coercive) |
| human_coder_2 | Second coder's classification |
| notes | Any notes about borderline cases or reasoning |

---

## Quality Control

1. **Code independently:** Do not look at the GPT classification column until after you have made your own judgment.

2. **Be consistent:** Apply the same criteria throughout the entire sample.

3. **Document uncertainty:** Use the notes column to explain any difficult decisions.

4. **Take breaks:** If fatigued, take a break to maintain coding quality.

5. **Discuss discrepancies:** After both coders complete the sample, review cases where coders disagree to establish consensus or document reasons for disagreement.

---

## Inter-Coder Reliability

After both coders complete their classifications, we will calculate:

1. **Cohen's Kappa:** Measure of agreement accounting for chance
2. **Percent Agreement:** Simple percentage of matching classifications
3. **False Positive Rate:** GPT classified as coercive but humans say not coercive
4. **False Negative Rate:** GPT classified as not coercive but humans say coercive

These metrics will be reported in the paper to validate the classification methodology.

---

## Contact

For questions about borderline cases or coding instructions, contact [research team contact].

---

## Summary Decision Tree

```
1. Is the post directed at a FOREIGN actor (nation, government, leader, international entity)?
   - NO -> NOT COERCIVE
   - YES -> Continue to step 2

2. Does the post contain THREATS or PRESSURE (explicit or implicit)?
   - NO -> NOT COERCIVE
   - YES -> Continue to step 3

3. Does the post imply CONSEQUENCES for non-compliance?
   (Economic penalties, military action, diplomatic withdrawal, sanctions)
   - NO -> NOT COERCIVE (unless clear pressure without stated consequences)
   - YES -> COERCIVE
```

---

*Document prepared for classification validation, addressing referee concerns about lack of independent validation of GPT-4o-mini classification.*
