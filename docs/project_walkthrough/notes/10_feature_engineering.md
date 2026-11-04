# 10. Feature engineering (notebook section 9, cells 49-53)

Plain idea: raw columns say what a member bought and did. Engineered features say how they behave. Each new variable answers a question that no single raw column answers. Every one needs a reason, a look at what it contains, and a note on how it might help clustering.

---

## Q10.1 Which new variables do we build, and what question does each answer? (cell 49)

**Question.** "Why these five, and what does each capture?"

**Idea in plain words.**

| feature | built as | question it answers |
|---|---|---|
| `tenure_days` | end (or extract date) minus start | how long has this member been with us (lifecycle, loyalty) |
| `utilization_ratio` | actual visits / entitled visits in the last period | how much of the paid plan does the member really use |
| `addon_breadth` | number of add-ons used (0 to 9) | how deep is the relationship |
| `value_per_visit` | `lifetime_value` / `total_visits` | what does one visit earn |
| `rfm_score` | mean of rank-scaled recency, frequency and monetary scores (0 to 1) | one number for "how recently, how often, how valuably" |

**How.** Markdown. `tenure_days` was built earlier (Q3.2).

**What we saw.** See the next entries.

**Why this decision.** Two members on the same tier can differ completely (paying and using vs paying and absent), and no raw column shows that. Rank scaling (not min-max) is used for RFM because `lifetime_value` and visits are very right-skewed; a rank is not pulled by a few extreme members (Q10.5).

**Check that it worked.** Q10.2 to Q10.6.

**Picture idea.** TikZ: five boxes, each with its formula and a small icon (calendar, gauge, stack of plugs, euro per footprint, three-bar RFM). Not data-based.

---

## Q10.2 What is `utilization_ratio`? (cell 50)

**Question.** "Why divide actual by entitled, and why is there no division by zero?"

**Idea in plain words.** A plan entitles a member to a number of visits per period. The ratio of what they used to what they were entitled to is 0 if they never came and 1 if they used all of it.

**How.** `df["actual_visits_last_period"] / df["entitled_visits_last_period"]`. The comment says: entitlement 0 is already missing (we set it to NaN in Q4.8), so there is no division by zero. Where entitlement is NaN, the ratio is NaN.

**What we saw.** count 15,099 (10 missing), mean 0.52, std 0.31, min 0.00, 25% 0.24, median 0.52, 75% 0.80, max 1.00.

**Why this decision.** Utilization separates paying-and-using from paying-and-absent (Q10.6). Opposite choice: use actual visits alone; but then a hot_desk member with 10 visits (heavy use of a small plan) looks the same as a private_office member with 10 visits (light use of a big plan).

**Check that it worked.** Max is exactly 1.00 and min 0.00, so the ratio stays inside 0 to 1 (a value above 1 would mean more visits than entitled).

**Picture idea.** Matplotlib histogram of `utilization_ratio` (from `data/acdc_members.csv`, `actual / entitled`), plus TikZ of a gauge: a bar of entitled visits (full length) with the actual part filled. The existing chart is the top-left panel of cell 52, split by tier and status (Q10.6).

---

## Q10.3 What is `addon_breadth`? (cell 50)

**Question.** "Why sum the flags?"

**Idea in plain words.** Count how many of the nine add-on services a member uses. Someone using five services is more embedded than someone using none, at any tier.

**How.** `df[flag_features].sum(axis=1)`. `axis=1` sums across columns for each row (True counts as 1).

**What we saw.** count 15,109, mean 1.83, std 1.51, min 0, median 1, 75% 3, max 8, no missing. Bar chart (cell 52, top right): 0 add-ons about 3,000 members, 1 about 4,500 (the most common), 2 about 3,100, 3 about 2,100, 4 about 1,350, 5 about 650, 6 about 200, 7 and 8 very few (counts read from the picture).

**Why this decision.** One number summarises nine sparse yes/no columns, which also helps against the curse of dimensionality (Q12.3). Opposite choice: weight add-ons by value (a meeting room counts more than a bike locker) if we knew their prices.

**Check that it worked.** Maximum 8 of a possible 9: no member uses all nine.

**Picture idea.** The bar chart in cell 52 (top right). To teach the idea: TikZ with nine plug icons, the used ones filled, count printed below, for two example members.

---

## Q10.4 What is `value_per_visit`? (cell 50)

**Question.** "Why `.where(total_visits > 0)`, and why can it be negative?"

**Idea in plain words.** Lifetime value divided by total visits: what a visit earns. High = pays a lot for few visits. Low = pays little for many.

**How.** `df["lifetime_value"] / df["total_visits"].where(df["total_visits"] > 0)`. `.where(cond)` keeps values where the condition is True and replaces the rest by NaN, so members with 0 visits give NaN, not infinity.

**What we saw.** count 12,391, mean 160.63, std 1,217.09, min -872.02, 25% 20.62, median 31.61, 75% 74.04, max 107,874.75. Missing: 2,718 (18%), which equals the number with unknown `lifetime_value`. Negative values exist because 81 members have a negative `lifetime_value` (cell 53 text; 82 before the copies were removed). By tier (cell 52, bottom left, boxes without outlier dots): hot_desk and flex about 30 to 40 euros, full_time median about 40, private_office median about 150, dedicated_desk the widest with a median near 25 and a box up to about 330 (read from picture).

**Why this decision.** Separates members who pay a lot for few visits (private offices) from those who pay little for many. It is a ratio, so it inherits the skew of both parts: mean 160 vs median 32 and max about 108,000.

**Check that it worked.** Missing count equals the unknown lifetime values (2,718 of 15,109 = 18.0%).

**Picture idea.** Existing chart (cell 52, bottom left). A re-draw: scatter of `total_visits` (x, log) vs `lifetime_value` (y, symlog) with lines of constant value per visit (10, 100, 1,000 euros), from `data/acdc_members.csv`.

---

## Q10.5 What is the RFM score and how is it built? (cell 50)

**Question.** "What is RFM? What do `rank(pct=True)` and `skipna=False` do?"

**Idea in plain words.** RFM is a classic way to rate customers by three questions: **R**ecency (how recently did they come?), **F**requency (how often?), **M**onetary (how much did they pay?). Each becomes a score from 0 to 1, and the RFM score is the average of the three.

**How.**
- `df["recency_days"].rank(pct=True)`: `rank` replaces each value by its position in the sorted list; `pct=True` divides by the count, giving a number between 0 and 1 (a member at the 90th percentile gets 0.9).
- `recency_score = 1 - rank(pct)`: we flip it, because a small number of days since the last visit is good. Recent = high score.
- `frequency_score = avg_weekly_visits.rank(pct=True)`, `monetary_score = lifetime_value.rank(pct=True)`.
- `df[[3 scores]].mean(axis=1, skipna=False)`: the mean of the three. `skipna=False` means if any one score is missing, the result is missing, so scores are comparable (not an average of two for some members and three for others).

**What we saw.** count 12,391, mean 0.50, std 0.22, min 0.02, 25% 0.29, median 0.53, 75% 0.67, max 0.99. Missing 2,718. Histogram (cell 52, bottom middle): two humps, one centred near 0.3 (about 1,000 members in the peak bin) and a second one near 0.6, with a long right shoulder to 1.0.

**Why this decision.** Rank scaling is the answer to skew: a member with 3.4 million euro would otherwise dominate any money score. Opposite choice: min-max scaling (value minus min divided by max minus min) would crush 99% of members near 0 because of the huge maximum.

**Check that it worked.** The score lies in 0.02 to 0.99 (a proper 0-1 scale). The two humps are not explained in the notebook (Open points, item 16): they probably mirror the two levels in the value dimension seen in the hexbin of cell 52 (bottom right, bands at about 300 and 5,000 to 10,000).

**Picture idea.** TikZ: three horizontal axes (days since last visit flipped, visits per week, euros), each with a point and a percentile arrow to 0..1, then an averaging box giving RFM. Data picture: histogram of `rfm_score` from `data/acdc_members_analysis_ready.csv` (the notebook's export), coloured by `plan_tier_clean` to test whether the two humps are tiers.

---

## Q10.6 What do the engineered features show that raw columns do not? (cells 51-53)

**Question.** "How do I read the six panels, and why the extra tables?"

**Idea in plain words.** Six small charts, one per feature, plus two tables of medians. The goal is to show that the tier does not tell you how a member behaves.

**How.** `state = df["is_active"].map({True: "active", False: "ended"})` turns the flag into words for the legend. The panels: (1) boxplot of utilization by tier, split by status (`hue="status"`); (2) histogram of tenure by status (`element="step"`); (3) bar chart of add-on counts (`value_counts().sort_index().plot(kind="bar")`); (4) boxplot of value per visit by tier; (5) histogram of RFM; (6) hexbin of utilization vs lifetime value. For (6), `known` removes missing and infinite values (`replace([np.inf, -np.inf], np.nan)`) and keeps `lifetime_value > 0`; `yscale="log"` is used because values span orders of magnitude. The first table is `groupby(["plan_tier_clean","is_active"])["utilization_ratio"].median().unstack()`: `unstack` moves the status level into columns.

**What we saw.**

Median utilization_ratio by tier and status:

| tier | ended | active |
|---|---|---|
| hot_desk | 0.46 | 0.51 |
| flex | 0.61 | 0.38 |
| dedicated_desk | 0.83 | 0.05 |
| full_time | 0.55 | 0.05 |
| private_office | 0.18 | 0.13 |

Median tenure and add-on breadth: ended 248.0 days and 1.0 add-on; active 583.0 days and 2.0 add-ons.

Panel descriptions:
- Panel 1: the boxes of active dedicated_desk and full_time members sit near the bottom (almost no use), while ended members' boxes are high.
- Panel 2 (tenure by status): ended members (orange) have a big spike below about 100 days and a flat spread out to 1,095; active members (blue) show a small spike near 0 (new joiners) and a tall spike at 1,095. The spike at 1,095 is the cap of the observation window (members present since the first day, the `start_censored` group, Q4.3).
- Panel 6: members of every value level appear at every usage level. Two bright bands at about 300 and 5,000 to 10,000 euros.

**What it means.** Active dedicated_desk members use a median of 0.05 of their plan against 0.83 for members who left. Full time: 0.05 against 0.55. Private office is low for both (0.13 and 0.18), so it is not a pattern of all premium plans. Tenure separates lifecycle stages. Value and usage are different dimensions.

**Why this decision.** The tier does not tell you whether a member uses the plan. This is the evidence for hypothesis H2 (paying but absent, Q14.3) and for a behaviour perspective separate from value.

**Check that it worked.** `value_per_visit` and `rfm_score` missing: 2,718 each, exactly the unknown lifetime values. `utilization_ratio` missing: 10 (the entitlement zeros).

**Picture idea.** Existing chart (cell 52, six panels). For the story "paying but absent" draw one panel (matplotlib): grouped bars of median utilization by tier for active and ended members from the table above, using one-sided styling. TikZ alternative: two gauge icons for a dedicated_desk member, ended (83% full) and active (5% full).

---

## A note on the tenure numbers in this section

`tenure_days` in cell 50 includes 149 members wrongly set to missing (Open points, item 1). You can see the effect in the notebook itself: the median tenure of ended members is 248.5 in cell 47 (before the second NaN line) and 248.0 in cell 52 (after it). Our rerun without the mistake: 148 missing instead of 297, overall median 283.0 instead of 282.5, ended 248.5 and active 583.0 (unchanged). The sizes of hypotheses H1 and H4 change slightly too (2,941 -> 2,971 and 4,452 -> 4,499). So the story does not change, but the counts printed in the notebook are slightly off.
