# Speaker notes for the EDA slides

*AI-assisted draft. These are starting points in plain spoken language. Each presenter should rewrite their part in their own words, and the AI help goes in the AI Usage Statement. The discussion lasts 10 to 15 minutes, so each slide gets about two minutes, and the rest is for questions.*

Every number below comes from the notebook (`notebooks/Group01_EDA_Code.ipynb`), with the section in brackets so you can find the evidence quickly when someone asks.

## Cover (10 seconds)
We are Group 01. Our question is simple: who are ACDC's members, and who is about to leave?

## Slide 1: Three out of four members have already left (2 min)
- The file has 15,450 members once we remove 15 rows that were copies of other rows (3.2). Those 15 were identical in every column and sat at the very end of the file, which is why we were comfortable dropping them.
- 74% of the members have already ended their membership. It goes from 87% on hot desk to 43% on dedicated desk (4.2).
- ACDC sees one big group today. We want to see the different kinds of members, so ACDC can decide who to win back, who to keep and what to offer.
- **If asked:** "Why call a member ended?" Because the end date is filled in. A member with no end date is active, but that only means nobody ended the membership, not that the person still comes (see slide 3).

## Slide 2: The raw file could not be used as it was (2.5 min)
- We did not find these problems by luck. We ran the same simple rules on every column (type, value list, spelling, round numbers, date format), and the rules flagged where to look (3.1). Then we proved each problem with a check or a chart (3.2 to 3.5).
- In total 3,478 members, 22.5%, break at least one rule (3.3).
- Pick two examples to tell in full:
  - *1970-01-01.* 3,954 members have that end date. It is the computer's zero date, so it means "no end date". These members swiped a median of 19 days before the extract, while ended members swiped 351 days before. So we replaced the date with an active flag.
  - *999 days since last visit.* 1,298 members. We checked their dates and 97.6% have a normal visit history, so 999 does not mean "never came". We treat it as missing and recompute recency from the last swipe.
- We did not treat every odd value as wrong. 597 members start on the same day, 2021-01-01, which looks like the start of the records, so we kept them and flagged them. The 82 negative lifetime values are small, so we kept them too (3.7 decision log).
- **If asked:** "Why not just delete the bad rows?" Because that would remove almost a quarter of the members and probably the most interesting ones. Most problems sit in one or two columns, so we repair or blank only those values.

## Slide 3: Premium members who still pay but have stopped coming (2.5 min)
- This is the finding we find most useful. Look at the grey bars first: premium members who left used 83% (dedicated desk) and 55% (full time) of their plan. Now the orange bars: the ones who are still active use 6% and 5%.
- In total 1,374 of 2,134 active premium members use less than a fifth of their plan. Their last swipe was a median of 174 days before the extract. They hold 12% of the known lifetime value.
- We checked that this is not just an unfinished billing period: the implied period length is the same for active and ended members (8.7 weeks) (7).
- Private office does not show the drop (0.13 against 0.18), so the pattern is about dedicated desk and full time.
- **Caution to say out loud:** we assume they are still paying because their membership has not ended. The data has no payment history, so ACDC should confirm this.

## Slide 4: A member's worth and a member's behaviour differ (2.5 min)
- Lifetime value follows how long someone has been a member (rank correlation 0.93) but hardly follows how much they use the space (0.10) (5.3).
- Who a member is matters little. Age, gender and account type explain almost nothing. Plan tier explains 40% of the spread in value.
- The chart puts every member on two axes: lifetime value (log scale) and the share of the plan used. The orange points are the 1,374 active premium members who use less than a fifth of their plan: high value, almost no use.
- **Why it matters:** judging members by value alone and judging them by behaviour alone would put many of them in different places.
- **If asked:** "Why a log scale?" Lifetime value is very skewed (the top 10% of members hold 67% of the value), so a normal scale would squeeze almost everyone into one corner.

## Slide 5: What we did, what it means for ACDC, and what limits it (2.5 min)
- What we did: we scanned all 31 columns with the same rules, and 19 raised a flag. We proved each problem, logged 25 decisions with a reason, repaired what other columns could recover, left the rest unknown and checked the result. Then we described the variables in five groups and built five new features.
- Bonuses, one sentence each: Eurostat shows independent workers are 2.3 to 4.2 times more likely to usually work from home, which fits a base that is 72% individual accounts (6). The dashboard lets ACDC filter and explore the members without code (8).
- What it means for ACDC: contact the paying but absent premium members first, look at the first months (30% of members leave within four months), and protect the long-standing heavy users of premium plans.
- Limits, honestly: 18% of lifetime values are unknown, 74% of the base has already left, and without visit by visit history we can see that premium members are absent but not when they stopped.

## Questions we should be ready for
- Why did you drop the 15 repeated members but keep other odd rows? (CLAUDE.md rule: reason plus evidence. See 3.2 and the decision log.)
- Why a signed log and not removing high values? The top 10% of members hold about 67% of the value, and they are the most valuable, so removing them would remove the point of the analysis.
- What would change your mind about the paying-but-absent group? Payment history showing that these members stopped paying, or a billing rule that makes them look inactive.
