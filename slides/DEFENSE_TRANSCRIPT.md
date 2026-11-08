# Defense transcript (Deliverable 1 discussion)

Target: about 7 minutes of talking, which leaves 5 to 8 minutes for the instructors' questions (the discussion is 10 to 15 minutes in total). Every number comes from the slides and `Group37_EDA_Code.ipynb`. Read it aloud once, then rewrite it in your own words: you will be asked to explain it, and the guide wants your own interpretation.

Bold text in [brackets] is a stage direction: what to show on screen.

---

## 0. Opening (30 s) [slide 1]

"Hello, we are Group 37. Our question is: who are ACDC's members, and who is about to leave? ACDC sees one big group. We want to find the kinds of members inside it, so ACDC can decide whom to market to, how to price plans and whom to keep.

One thing first, about AI. We used Claude Code to write the code, the comments, the descriptions and the slide text. We reviewed all of it, and I can explain any part of it today. It is written on the cover and in the notebook."

## 1. The data and the business question (45 s) [slide 2]

"The file has 15,465 rows. We removed 356 copies and kept 15,109 members. 15 were repeated member ids that are identical in every column and sit at the end of the file, which looks like an export error. The other 341 are the same member under a second id. We dropped them only because every column matched, so they were genuine copies. If the values had differed, we would have kept them, because a repeated id can be a renewal.

74% of members have already ended their membership. So retention is the real question.

We look at three views of a member: value, behaviour and lifecycle. In CRISP-DM terms, this deliverable covers business understanding, data understanding and the first part of data preparation. Deliverable 2 builds the segments."

## 2. Data quality: how we found the problems (1 min 15 s) [slide 3]

"We did not find problems by luck. We ran the same simple rules on every column: type checks, value lists, spelling, placeholder scans and cross-field rules, such as 'end date before start date'. 3,352 members, 21.7%, break at least one rule.

Two examples, in full.

First, 1970-01-01. It is the computer's zero date. 3,956 members have it as their end date. Their last swipe was a median of 19 days before the extract, against 351 days for members who really ended. So it means 'no end date', and we converted it on purpose.

Second, 999 in 'days since last visit', 1,298 members. It disagrees with the actual dates, so it is a placeholder, and we set it to missing.

This matters because clustering measures distance. A 999 would look like a real, extreme member and would pull a cluster towards it.

We did not treat every odd value as wrong. 82 members have a negative lifetime value. They could be refunds on short memberships or sign errors, and the data cannot tell which, so we kept and flagged them. We also did not delete the bad rows, because that would lose members. Every one of these decisions has its evidence and reason in the decision log in section 4 of the notebook."

## 3. The main finding (1 min 30 s) [slide 4]

"This is the finding we find most useful and most unexpected.

The teal and coral bars show the share of the plan that members actually use. Dedicated-desk members who left used 83% of their plan. Dedicated-desk members with no end date use 5%. For full-time members it is 55% against 5%. Private office is low for both groups, so this is not a pattern of all premium plans.

1,128 of the 1,772 active dedicated-desk and full-time members use less than a fifth of their plan. Their last swipe was a median of 190 days ago, and they hold about 9% of the known lifetime value. We call them 'paying but absent'. They are the most at risk: they have not left yet, but they behave like members who are about to.

A second point. Lifetime value follows tenure, with a rank correlation of 0.93. It does not follow usage, with 0.11. So value and behaviour are two different dimensions, which supports using separate views. Also, the Pearson correlation between tenure and value is only 0.13, because a few huge values flatten it. This is why we plot the data and do not trust one number.

The caution, which I want to say out loud: 'no end date' is not proof that they still pay. The file has no payment history, so ACDC should confirm it."

## 4. Hypotheses about segments (1 min) [slide 5]

"From the EDA we expect four to six kinds of members. These are hypotheses that clustering will test, not results.

One, established high-value members: about 20%, median tenure 816 days, median value about 10,700 against 1,650 overall. Two, paying but absent: about 7%. Three, new engaged regulars: about 9%, a few months in, visiting often, value still low. Four, short-stay light users: about 30%, hot desk or flex, gone within six months. Five, add-on heavy members: about 15%, probably overlapping the first group.

35% of members fit none of these rules, so we expect a middle group. Four patterns plus a middle group gives us about five, and each of the three views supports about three levels, so we say four to six clusters.

What separates them: tenure, lifetime value, plan utilisation, recency and plan tier."

## 5. Risks for clustering and the plan (1 min 30 s) [slide 6]

"Four risks, with our plan for each.

Scale. In raw units, lifetime value alone makes up 89% of the squared distance between two random members. After standardising, the biggest share is 15%. Long tails need a log or a cap first. Because 81 values are negative, a plain log fails, so we need a signed log or a shift.

Missing values. 18% of lifetime values are unknown, and that is our value view. We will compare two fill-in methods, the median and nearest neighbours, and see whether the clusters change.

Outliers. We looked for multidimensional outliers with two methods, k-nearest-neighbour distance and Isolation Forest. They flag 280 members, and 24 of them by both. 15.7% of those 280 are in the top 1% by value, and 20.7% carry a data-quality flag. So some are our best members and some are data problems. We keep them, rerun the clustering without them and compare. A separate group of 46 members has a lifetime value above 100,000, which is about 136 times the median of their own tier. They could be big accounts or values in the wrong unit, so we flagged them and would ask ACDC.

Dimensionality. The spread of distances falls from 0.6 with two variables to 0.3 with eight. So we use a few variables per view, at least two algorithms per view, and then merge the views into one segmentation.

The two bonuses are in the separate bonus notebook: the outlier detection and an interactive dashboard that lets ACDC managers explore the data without code."

## 6. Close (20 s)

"To summarise: we cleaned the data with documented evidence, found that some premium members who still pay have stopped coming, and set out five hypotheses and four risks for Deliverable 2. Thank you. We are happy to take questions."

---

## Likely questions, with short answers

**Why did you drop the duplicates, and why not just any repeated id?**
`member_id` is the entity key, so exact copies are safe to drop. The 15 repeated ids are identical in every column and sit at the end of the file. If the values had differed, we would have investigated, since it could be a renewal or a plan change.

**Why keep the 46 members with a lifetime value above 100,000 and the negative values?**
IQR outliers can be the most valuable members, and odd does not mean wrong. We flagged them (`value_extreme`) and kept them. The alternative, deleting them, would remove possible real large accounts. We rerun without them in Deliverable 2 to see the effect.

**Why convert 999 and 1970-01-01 and not other values?**
Because we had evidence for each. 1970-01-01 is the zero date, and the swipe dates agree with 'no end date'. 999 disagrees with the dates. Each conversion has a before and after count in the notebook.

**Why standardise?**
Clustering is distance based (Lab 01). Without scaling, lifetime value is 89% of the distance, so the clusters would only be a value split.

**Why do you use Spearman and Pearson?**
Pearson only captures linear relationships and is sensitive to huge values. Spearman uses ranks. The gap between 0.93 and 0.13 for tenure and value shows the long tail.

**How sure are you about 'paying but absent'?**
Not sure. It is an assumption from the missing end date. There is no payment data. That is why we call it a hypothesis and recommend that ACDC checks.

**How did you choose 4 to 6 clusters?**
By reasoning, not by an algorithm: four patterns plus a middle group, and three views with about three levels each. Deliverable 2 will test it with silhouette and the elbow method.

**What did the AI do, and what did you do?** (answer honestly, in your own words)
Claude Code wrote the code, the comments, the descriptions and the slide text. We reviewed it, checked the numbers against the notebook, chose which checks and decisions to keep, and we interpret the findings. Be ready to open any cell and explain what it does. If you cannot explain a cell, say so and look at it, rather than guess.

**What would you do with more time?**
Ask ACDC for payment data, check the 46 extreme values, and compare the two missing-value methods on the final clusters.

---

## Before you go in

- Open the notebook and the slides, with section 4 (decision log), section 11 (scaling) and section 12 (hypotheses) ready to jump to.
- Know where each number lives: 15,109 and 356 (section 4), 3,352 (slide 3 and section 4), 89% and 15% (section 11), 280, 24 and 46 (section 12 and the bonus notebook).
- Numbers in `docs/project_walkthrough/` and the teaching guide still show the old values (15,450, 291, 19, 155, 3,350). Do not use those.
- If Joseth presents too, split it as: you take sections 0 to 3, Joseth takes sections 4 to 6.
