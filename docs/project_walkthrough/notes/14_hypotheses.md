# 14. Preliminary signals and hypotheses about the customer groups (notebook section 13, cells 67-69)

A **hypothesis** here is a specific, checkable guess about the groups that clustering should find. It names the evidence from this notebook, the features that should separate the group, and what would show the guess is wrong. We state five (H1 to H5). To size each one we use a transparent rule (a threshold, not a clustering algorithm). The rules overlap on purpose: real clusters will not follow our thresholds.

---

## Q14.1 How do we turn a guess into a number, and how do we read the table? (cell 68)

**Question.** "What does the `groups` dictionary do? What is in the big table?"

**Idea in plain words.** Each hypothesis becomes a yes/no rule on features we already built. We then count how many members satisfy it and describe them by their medians. This tells us whether the guessed group is big enough to matter and whether its profile fits the story.

**How.**
- `groups = {name: boolean mask}`. Examples: `df["is_active"] & premium & (df["utilization_ratio"] < 0.2)`. `&` means "and". A comparison with NaN gives False, so members with an unknown value do not join a group.
- `premium = plan_tier_clean.isin(["dedicated_desk","full_time"])`.
- `rows = {name: {"members": m.sum(), "% of members": 100*m.mean(), "% active": ..., **df.loc[m, profile_cols].median()}}`: `**` unpacks the Series of medians into the dictionary.
- `inside = pd.concat(groups.values(), axis=1)`; `inside.any(axis=1).mean()` is the share that meets at least one rule; `(inside.sum(axis=1) >= 2).mean()` meets two or more.

**What we saw.**

| group | members | % of members | % active | median lifetime_value | median tenure | median utilization | median recency | median add-ons |
|---|---|---|---|---|---|---|---|---|
| H1 Established high-value | 2,941 | 19.5 | 43.9 | 10,744.2 | 817.0 | 0.5 | 7.0 | 3.0 |
| H2 Paying but absent (premium) | 1,128 | 7.5 | 100.0 | 8,335.6 | 772.0 | 0.0 | 190.0 | 1.0 |
| H3 Engaged regulars | 1,307 | 8.7 | 100.0 | 638.0 | 81.0 | 0.8 | 4.0 | 2.0 |
| H4 Short-stay light users | 4,452 | 29.5 | 0.0 | 324.9 | 66.0 | 0.4 | 38.0 | 1.0 |
| H5 Add-on heavy | 2,301 | 15.2 | 26.3 | 9,451.5 | 629.0 | 0.7 | 5.0 | 4.0 |
| everyone | 15,109 | 100.0 | 25.6 | 1,652.7 | 282.5 | 0.5 | 11.0 | 1.0 |

Printed: rank correlation of `addon_breadth` with `tenure_days`: 0.39, with `lifetime_value`: 0.52. "65% of members meet at least one rule; 14% meet two or more."

**Why this decision.** Thresholds are judgement (tenure 365 days, 75th percentile of value, utilization 0.2 and 0.6, 30 days, 180 days, 4 add-ons) and the notebook says they are not an algorithm. Opposite choice: derive groups only from clustering in D2. The point of doing both is that D2 can check whether the clusters match these guesses.

**Check that it worked.** The sizes in the table match the text of cell 69 (about 20%, 7%, 9%, 30%, 15%). A circularity to keep in mind: some table cells restate the rule. H2 requires active members with utilization below 0.2, so "100% active" and "median utilization 0.0" are partly by definition; likewise H4 is "ended" by rule, so "0% active". The informative cells are the ones the rule does not fix: value 8,336, tenure 772, recency 190 for H2 (Open points, item 15).

**Picture idea.** Redraw (matplotlib): a horizontal bar chart of group sizes (% of members) with the overlap shown as a second bar "also in another group", or an UpSet-style chart of the five masks. Computation: the `groups` dictionary on `data/acdc_members_analysis_ready.csv` (it already contains the needed columns). A TikZ alternative: five overlapping ovals sized roughly by the percentages, inside a rectangle for all members, with a blank space for the 35% who match no rule.

---

## Q14.2 H1: established high-value members (about 20%) (cells 68-69)

**Question.** "What is the story, and what would prove it wrong?"

**Idea in plain words.** Members who have stayed over a year and are in the top quarter by value form a core of loyal, high-paying members.

**How.** Rule: `tenure_days >= 365` and `lifetime_value >= its 75th percentile`.

**What we saw.** 2,941 members (19.5%), 43.9% active, median value 10,744 vs 1,653 for everyone, median tenure 817 vs 282.5, utilization 0.5, recency 7, 3 add-ons. Supporting evidence: value follows tenure (rank 0.93) and tier (eta squared 0.40).

**Features that should separate it.** `tenure_days`, `lifetime_value`, `n_renewals`, plan tier.

**We would be wrong if.** Value splits into clearly different usage patterns; then H1 is really two groups (see H2).

**Why this decision.** Value and tenure are almost the same ranking (0.93), so this is the "obvious" group. Because of that tight link, the rule partly defines the group by its own variables (a high value and long tenure is nearly one condition). A fair test in D2 is whether clustering finds this group using other features.

**Check that it worked.** The profile fits (long tenure, high value). Not a test of the hypothesis, only a sizing.

**Picture idea.** Scatter (hexbin) of `tenure_days` vs `lifetime_value` (as the left panel of cell 44) with the H1 region shaded (x above 365, y above the 75th percentile). Data: the same columns.

---

## Q14.3 H2: paying but absent premium members (about 7%) (cells 68-69)

**Question.** "Is it real that some premium members pay and do not use the space?"

**Idea in plain words.** Active dedicated_desk or full_time members with utilization below 0.2: they are still on the books and presumably paying, but rarely come. They may be at risk of leaving.

**How.** Rule: `is_active & premium & utilization_ratio < 0.2`. The same rule is exported as `paying_but_absent` (cell 72, Q15.3) for the dashboard.

**What we saw.** 1,128 members (7.5%), all active (by rule), median utilization 0.0, recency 190 days, lifetime value 8,336, tenure 772, 1 add-on. Background from cell 52: active dedicated_desk median utilization 0.05 and full_time 0.05, against 0.83 and 0.55 for ended members.

**Features that should separate it.** `utilization_ratio`, `recency_days`, plan tier.

**We would be wrong if.** Clustering puts them with the engaged members, or "no end date" turns out to mean they have already stopped paying (the file has no payment history).

**Why this decision.** It is the clearest case where tier alone misleads, and it has a direct business meaning (retention). Opposite choice: treat "active" as engaged, which Q9.6 rejects (847 active members with no swipe for 180+ days).

**Check that it worked.** The members exist in volume (1,128), and the median recency of 190 days says they really have not been seen for about six months. The notebook cannot show that they still pay.

**Picture idea.** Matplotlib scatter: x = `recency_days`, y = `utilization_ratio`, only active premium members, highlight the box utilization < 0.2 (the 1,128). Or TikZ: a gauge near empty with a euro sign above it ("pays, does not come").

---

## Q14.4 H3: engaged regulars (about 9%) (cells 68-69)

**Question.** "Who are the active members who come often?"

**Idea in plain words.** Active members with utilization of at least 0.6 and a last swipe within 30 days. The notebook calls them "new engaged regulars" in the table of cell 69, because their median tenure is only 81 days. Their value is low so far (638).

**How.** Rule: `is_active & utilization_ratio >= 0.6 & recency_days <= 30`.

**What we saw.** 1,307 members (8.7%), 100% active (by rule), median value 638 (cell 69 text says 637, a rounding difference), tenure 81, utilization 0.8, recency 4, 2 add-ons.

**Features that should separate it.** `utilization_ratio`, `recency_days`, `tenure_days`.

**We would be wrong if.** Their value catches up with H1 quickly, so they are not a separate group.

**Why this decision.** Low value is mostly low tenure: they have had little time to accumulate value. This is a clue that value must be read together with tenure (lifecycle perspective).

**Check that it worked.** Profile consistent with the story.

**Picture idea.** Strip plot (matplotlib) of `tenure_days` for H3 vs H1 members with medians marked (81 vs 817) to show "new vs established".

---

## Q14.5 H4: short-stay light users (about 30%) (cells 68-69)

**Question.** "Who are the biggest group?"

**Idea in plain words.** Hot desk and flex members who left within 180 days.

**How.** Rule: `plan_tier_clean in (hot_desk, flex) & tenure_days < 180 & ~is_active`.

**What we saw.** 4,452 members (29.5%), 0% active (by rule), median value 324.9, tenure 66, utilization 0.4, recency 38 days, 1 add-on.

**Features that should separate it.** Plan tier, `tenure_days`, status.

**We would be wrong if.** Their tenure is spread out and no dense group appears. In Q8.1 the tenure histogram does show a spike below about 100 days, which supports the idea.

**Why this decision.** The largest group, so a segmentation that misses it would be missing a third of members. Business meaning: short, cheap trials of the space.

**Check that it worked.** The spike in the tenure histogram (cell 37 and cell 52 panel 2, ended members).

**Picture idea.** Histogram of `tenure_days` for ended hot_desk and flex members (matplotlib), with a vertical line at 180 days. The spike should sit left of the line.

---

## Q14.6 H5: add-on heavy members (about 15%) (cells 68-69)

**Question.** "Are add-on users a group or just long-tenure members?"

**Idea in plain words.** Members who use at least 4 of the 9 add-ons. We check whether that is a copy of tenure.

**How.** Rule: `addon_breadth >= 4`. `df["addon_breadth"].rank().corr(df["tenure_days"].rank())` and the same with `lifetime_value` test the overlap.

**What we saw.** 2,301 members (15.2%), 26.3% active, value 9,451.5, tenure 629, utilization 0.7, recency 5, 4 add-ons (by rule at least 4). Rank correlation of `addon_breadth`: 0.39 with tenure, 0.52 with lifetime value.

**Features that should separate it.** `addon_breadth`, the add-on flags.

**We would be wrong if.** Add-on breadth is only a proxy for tenure and tier, so no separate group appears. The correlation with tenure is 0.39, lower than the 0.52 with value, so it is not a copy of tenure.

**Why this decision.** H5 probably overlaps H1 (high value, long tenure), so it adds a feature rather than a group (Q14.7). Opposite choice: merge H5 into H1.

**Check that it worked.** The correlations printed above.

**Picture idea.** Bar chart (matplotlib) of median `lifetime_value` by `addon_breadth` (0 to 8) from `data/acdc_members_analysis_ready.csv`; if it climbs steadily it supports "value follows breadth". Add the share of H1 members in each bar.

---

## Q14.7 How many clusters do we expect, and what is the middle group? (cell 69)

**Question.** "Where does 'between 4 and 6 clusters' come from?"

**Idea in plain words.** Counting patterns: H1 to H4 give four patterns; the unmatched members suggest a fifth; H5 probably overlaps H1 and adds a feature, not a group; and each project perspective supports about three levels (value low/medium/high; behaviour absent/occasional/regular; lifecycle new/established/ended), which when merged should give five or six segments. So we start with 4 to 6.

**How, what we saw.** 35% of members meet none of the rules (65% meet at least one, 14% two or more). The notebook expects them to form a **middle group** of average value and average usage that the thresholds do not describe, and that group is the part most likely to blur cluster boundaries.

**Most important differentiating features (the notebook's list).** `tenure_days`, `lifetime_value`, `utilization_ratio`, `recency_days`, plan tier.

**Anticipated challenges.** A heavily skewed value variable, 18% of `lifetime_value` missing, negative values, "active" members who are no longer active, and a binary add-on block that carries a different kind of information.

**Why this decision.** A starting point, not a result: D2 tests several cluster counts with a validity measure (silhouette-style scores or similar, to be decided in D2). Opposite choice: choose k only from the data.

**Check that it worked.** Not testable now.

**Picture idea.** TikZ: a table of three perspectives x three levels with a "merge" arrow and the range "4 to 6 segments" below. Or a Venn/UpSet picture of the five rules and the 35% outside.
