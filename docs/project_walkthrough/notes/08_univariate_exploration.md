# 08. Univariate exploration: one variable at a time (notebook section 7, cells 36-41)

Univariate means "one variable at a time". We look at shape (histogram), spread and outliers (boxplot), skew, and the proportion of rare cases.

Plain-word glossary used here:
- **Quartiles**: Q1 (25% of values are below), median (50%), Q3 (75%). **IQR** = Q3 minus Q1, the width of the middle half.
- **Tukey fences**: Q1 minus 1.5 x IQR and Q3 plus 1.5 x IQR. Values outside are outlier *candidates*.
- **Skew**: how lopsided a distribution is. Positive skew (right skew) = a long tail of large values. For a perfectly symmetric shape skew is 0; above about 1 is strongly skewed.
- **Median vs mean**: the median is the middle value, so one huge value cannot move it. The mean is the sum divided by the count, so a huge value drags it up. When mean is far above median, the tail is pulling.

---

## Q8.1 What does each metric variable look like? (cell 37)

**Question.** "Histogram plus boxplot for every metric variable. What do I read from them?"

**Idea in plain words.** The histogram shows how many members fall in each range. The boxplot underneath shows the same variable as a box (middle half), a line (median), whiskers (fences) and dots (candidates for outliers). Together they show where most members are and how long the tail is.

**How.**
- `plt.subplots(2, 7, figsize=(22, 6), gridspec_kw={"height_ratios": [3, 1]})`: a grid of 2 rows by 7 columns; the top row is three times taller than the bottom row.
- `zip(axes[0], axes[1], metric_features)` pairs the top axis, the bottom axis and a variable name.
- `sns.histplot(df[col], bins=40)` draws a histogram with 40 bins; `sns.boxplot(x=df[col], fliersize=2)` draws a horizontal boxplot with small dots.

**What we saw.** One picture with 7 panels: age, n_colleagues_on_account, plan_days_per_week, tenure_days, recency_days, total_visits, avg_weekly_visits.
- `age`: a bell shape centred in the mid-30s (about 20 to 60, a few dots up to 93).
- `n_colleagues_on_account`: a tall bar at 0 (about 11,000 members), then falling, up to 9.
- `plan_days_per_week`: four bars only, at 2, 3, 5, 7.
- `tenure_days`: a big spike below about 100 days (new members), a flat plateau from 100 to about 1,000 days, a second spike at 1,095 (the cap, members present since the first day of the records).
- `recency_days`, `total_visits`, `avg_weekly_visits`: almost all members in the first bar, with a very long thin tail to the right (total_visits up to 6,530, avg_weekly_visits up to 47.4).

**Important note.** The grid has 14 slots but only 7 variables are drawn: `meeting_room_hours`, `event_space_hours`, `guest_passes_issued`, `entitled_visits_last_period`, `actual_visits_last_period`, `n_renewals` and `lifetime_value` are not plotted. The reason is `zip` stops at the shortest list (7 columns). The notebook's text about "most visit, add-on and value variables" being skewed relies on the table in Q8.2, not on this picture. See Open points, item 11.

**Why this decision.** Visual first, because a number can hide the shape (for example the spike at 1,095 days). Opposite choice: skip charts for binary variables (we do), use counts instead (Q8.4).

**Check that it worked.** Not applicable (exploration).

**Picture idea.** Existing chart (cell 37) shows the first 7. A re-draw should show all 14: matplotlib `plt.subplots(2, 14)` or two figures of 7, same code with `metric_features[7:]`, from `data/acdc_members.csv` after the repairs (or from `data/acdc_members_analysis_ready.csv` which has them). For a teaching picture, draw one skewed variable with the mean and median marked as vertical lines (use `lifetime_value`, symlog x-axis): the gap between the two lines is the skew.

---

## Q8.2 How skewed is each variable, and how many members are "outliers"? (cell 38)

**Question.** "What do `skew`, `outside IQR fences` and the 63% mean? And what is the '5% rule of thumb'?"

**Idea in plain words.** For each metric variable: its skew, its median and mean side by side, its maximum, and the share of values outside the Tukey fences. The second part asks a practical question: if we deleted every member who is outside the fences on any variable, how many members would be left?

**How.**
- `tukey_share(s)`: `s.quantile([0.25, 0.75])` gives Q1 and Q3; the function returns the share of values below Q1 - 1.5 IQR or above Q3 + 1.5 IQR. `|` is "or".
- `df[metric_features].skew()` computes skew per column.
- `keep = pd.concat([...], axis=1).all(axis=1)`: for every feature a True/False column "not missing and not outside the fences"; `.all(axis=1)` keeps a member only if True for ALL 14.
- `(~keep).mean()`: the share removed. The rule of thumb says not to lose more than about 5% of the rows.

**What we saw.**

| variable | skew | median | mean | max | outside IQR fences |
|---|---|---|---|---|---|
| meeting_room_hours | 38.20 | 0.00 | 27.50 | 12,372.00 | 0.22 |
| lifetime_value | 28.83 | 1,652.69 | 7,311.39 | 3,371,260.00 | 0.06 |
| avg_weekly_visits | 10.26 | 1.42 | 1.78 | 47.40 | 0.02 |
| event_space_hours | 9.19 | 0.00 | 5.18 | 602.80 | 0.12 |
| guest_passes_issued | 7.25 | 0.00 | 5.77 | 589.00 | 0.16 |
| total_visits | 6.85 | 35.00 | 111.66 | 6,530.00 | 0.11 |
| recency_days | 5.12 | 11.00 | 39.69 | 1,212.00 | 0.10 |
| n_colleagues_on_account | 2.29 | 0.00 | 0.58 | 9.00 | 0.09 |
| n_renewals | 1.42 | 0.00 | 1.02 | 6.00 | 0.01 |
| actual_visits_last_period | 1.06 | 10.00 | 13.80 | 60.00 | 0.02 |
| plan_days_per_week | 0.87 | 3.00 | 3.38 | 7.00 | 0.00 |
| entitled_visits_last_period | 0.73 | 26.09 | 27.54 | 78.27 | 0.00 |
| tenure_days | 0.65 | 283.00 | 374.95 | 1,095.00 | 0.00 |
| age | 0.44 | 34.00 | 34.75 | 93.00 | 0.01 |

Printed: "Dropping every member outside the IQR fences on ANY metric feature would remove 63% of the members (rule of thumb: 5%)."

**What it means.**
- The tail variables have a mean far above the median: `lifetime_value` mean 7,311 vs median 1,653; `meeting_room_hours` mean 27.5 vs median 0.
- Applying the IQR rule to every feature at once would remove 63% of members, far above 5%. So the rule cannot be the default outlier treatment.
- Caveat: the 63% is not all outliers. The code also counts a member as removed if ANY of the 14 values is missing (`~df[c].isna()`). Our rerun on the cleaned table: 25.7% of members have at least one missing metric value, and 51.1% are outside a fence on some variable when missing values are ignored. So 63% mixes the two. The conclusion (the rule cannot be our default) still holds with 51%. See Open points, item 12.
- Many variables with median 0 (hours, passes) have a tight IQR (0 to 0 or close), so the fences sit at 0 and every non-user looks "outside". That is why `meeting_room_hours` shows 22% outside, and the IQR rule is not meaningful there.

**Why this decision.** Evidence-based: inspect before treating. Do not remove just because a rule flags. Opposite choice: if the outliers were errors, removal or capping would be justified. They are not mostly errors (Q8.3).

**Check that it worked.** Not applicable. The decision "keep, transform or cap in D2" is carried forward in sections 11, 12, 14.

**Picture idea.** Matplotlib bar chart from the table: x = variable, y = skew (sorted), with a dashed line at skew = 1. Add a second small panel with the pair median vs mean as dot pairs on a log axis. TikZ for the concept: a right-skewed curve with markers "median" (left of the peak's shoulder) and "mean" (pulled right) and an arrow labelled "the tail pulls the mean".

---

## Q8.3 Are the extreme `lifetime_value` members errors, or our best members? (cell 39)

**Question (comment).** "Inspect before removing: are the extreme lifetime values errors, or our best members?"

**Idea in plain words.** Take the top 1% of members by lifetime value, and compare them with everyone else on other variables. If they were data errors, they would look ordinary on tenure, visits and tier. If they are real top customers, they should have long tenure, many visits and premium tiers.

**How.** `top = df.nlargest(int(len(df) * 0.01), "lifetime_value")`: `nlargest(n, col)` returns the n rows with the largest value; `int(15109 * 0.01)` is 151 members. `df.drop(top.index)` is everyone else. Medians of four columns are put in a table.

**What we saw.**

| | top 1% by lifetime_value | everyone else |
|---|---|---|
| tenure_days (median) | 927.0 | 280.0 |
| total_visits | 149.0 | 35.0 |
| n_renewals | 1.0 | 0.0 |
| lifetime_value | 32,816.4 | 1,581.0 |

Tier mix of the top 1%: private_office 0.43, flex 0.26, full_time 0.15, hot_desk 0.12, dedicated_desk 0.03.

**What it means.** The top group stays about three times longer, visits four times more, and 43% are private_office (the most expensive tier). They look like real, long-standing, big customers. Removing them would delete the most valuable members, so for clustering they should be kept and handled with a transformation or a cap in D2.

**Caveat (Open points, item 9).** The top 1% has a median of 32,816, but the largest value is 3,371,260. Our own check shows 46 members have a value above 100,000 (17 above 1,000,000) while no member lies between 86,250 and 100,000. Those 46 are spread over all tiers (flex 18, full_time 10, private_office 6, dedicated_desk 5, hot_desk 5). A flex member with a million-euro lifetime value looks less credible than the group median suggests. The notebook's conclusion rests on the median of the top 151, which hides these 46. Also: 26% of the top 1% are flex and 12% hot_desk, whose typical value is far lower (section 9, Q9.5).

**Why this decision.** Keep, do not delete. Opposite choice: if the extreme values turned out to be a unit error (for example cents instead of euros), they would be repaired, not kept.

**Check that it worked.** Not applicable (no data changed).

**Picture idea.** Matplotlib (from `data/acdc_members.csv`, after cleaning `lifetime_value`): a strip or histogram of `lifetime_value` on a log axis, coloured by tier, with vertical lines at the 99th percentile (26,122), at 100,000 and at 1,000,000. It would make the gap between 86,250 and 100,000 and the 46 members visible. Second panel: scatter of `tenure_days` vs `lifetime_value` (log y) for the top 151 members.

---

## Q8.4 How are the categories and add-ons distributed? (cell 41)

**Question (comment).** "Categorical variables: countplots ordered by frequency, looking for rare categories and high cardinality."

**Idea in plain words.** For non-metric variables, bars show how many members are in each category. We look for tiny categories (too few members to be a group) and for variables with very many categories (high cardinality, hard to one-hot encode).

**How.** `df[col].value_counts().index` gives categories sorted by count; `sns.countplot(data=df, y=col, order=order)` draws a horizontal bar per category. The table is `df[flag_features].mean().mul(100).round(1).sort_values()`: the mean of True/False columns is the share of members using, times 100.

**What we saw.** Six bar charts (one picture, 2 rows x 3 columns):
- plan_tier_clean: flex and hot_desk about 5,200 and 5,000, full_time about 2,400, dedicated_desk about 1,500, private_office about 650.
- gender_clean: Female about 7,600, Male about 6,400, Unknown and Other about 500 each.
- country_clean: Portugal about 10,000, United Kingdom, Germany, Spain, France, Netherlands, Other (Europe), Unknown, Ireland (about 1,100 down to 250).
- industry_clean: Information Technology about 3,400, Consulting, Design & Creative, Marketing & PR (about 1,900 each), down to Real Estate about 550.
- is_team_account: False about 10,800, True about 4,200.
- is_active: False about 11,200, True 3,875 (25.6%).
(Bar lengths read from the picture; exact counts are not printed by the cell, except `is_active` True = 3,875 which appears in cell 47.)

Add-on usage (% of members using):

| add-on | % |
|---|---|
| uses_bike_locker | 0.2 |
| uses_event_space | 12.0 |
| uses_storage | 14.8 |
| uses_guest_passes | 18.2 |
| uses_day_passes | 22.0 |
| uses_mail_handling | 23.1 |
| uses_phone_booths | 25.8 |
| uses_print | 32.3 |
| uses_meeting_rooms | 34.1 |

**What it means.** The plan tiers are very unbalanced (private_office is the smallest). Portugal dominates the country variable, so country is weak for splitting. The bike locker is used by 0.2% (about 30 members), so almost no information: a near-constant column adds noise to a distance (see Q12.3).

**Why this decision.** The categories were already merged in Q2.5, so the count of categories is now small (3, 5, 8, 11, 2, 2) and no variable has high cardinality. Opposite choice: merge small categories (for example Other and Unknown in gender) only if a model needs it; not done here.

**Check that it worked.** Category counts match the "categories after" column of Q2.5 (3, 5, 8, 11).

**Picture idea.** Existing chart (cell 41). For the add-on table, redraw as a horizontal bar chart (matplotlib) sorted by percent, with a thin vertical line at 5% to show which add-ons are rare. Computation: `df[flag_features].mean()*100` on `data/acdc_members.csv`, with `uses_print` converted to bool.
