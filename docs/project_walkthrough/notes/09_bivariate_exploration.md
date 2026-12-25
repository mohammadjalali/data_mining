# 09. Bivariate exploration and first behavioural signals (notebook section 8, cells 42-48)

Bivariate means "two variables at a time". We look for variables that move together (relationships), for differences between groups, and for what the tier does and does not explain.

Words used:
- **Pearson correlation r**: a number from -1 to 1 for how well two variables follow a straight line together. 0 = no linear relation.
- **Spearman correlation (rho)**: the same idea, but computed on ranks (the position of each value when sorted). It sees any steadily rising or falling relation, straight or curved, and one huge value cannot dominate it.
- **Hexbin**: a scatter plot that counts points inside small hexagons, so thousands of overlapping points are shown as colour density.

---

## Q9.1 Which numeric variables move together (Pearson)? (cell 43, heatmap)

**Question.** "Why annotate only |r| >= 0.5, and why only the lower triangle?"

**Idea in plain words.** A correlation heatmap is a square grid with one cell per pair of variables. Only half is needed because the pair (A, B) equals (B, A) and the diagonal is always 1. We write the number only when the relation is strong enough to matter, so the strong ones are easy to spot. The colour scale is fixed to -1 .. 1 so a weak value does not look strong.

**How.**
- `corr = df[metric_features].corr()` computes Pearson r for all 14 x 14 pairs (missing values are skipped pairwise).
- `mask = np.triu(np.ones_like(corr, dtype=bool))` builds a True/False grid, True on the diagonal and above (`triu` = upper triangle). `mask=mask` hides those cells.
- `labels = np.where(corr.abs() >= 0.5, corr.round(2).astype(str), "")`: write the rounded number as text if |r| >= 0.5, otherwise an empty string.
- `cmap="vlag"` is a blue-white-red scale, `center=0, vmin=-1, vmax=1` pin white at 0 and the ends at -1 and 1.

**What we saw.** Annotated cells: entitled_visits_last_period with plan_days_per_week 0.91; actual_visits with total_visits 0.76; total_visits with avg_weekly_visits 0.67; entitled with tenure_days 0.66; actual with avg_weekly 0.66; total_visits with tenure_days 0.59; tenure_days with plan_days_per_week 0.57; n_renewals with tenure_days 0.55. The `lifetime_value` row is nearly white everywhere.

**What it means.** The strongest relation is entitlement and plan length (0.91): the entitlement is set by the plan, so one of them is redundant (Q11.1). Visits relate to tenure (longer members have visited more). `lifetime_value` seems unrelated to everything, but that is misleading (Q9.2).

**Why this decision.** Design rules from the course: annotate only what matters, fix the scale, show one half. Opposite choice: annotate all cells (cluttered, 91 numbers).

**Check that it worked.** Not applicable.

**Picture idea.** Existing chart (cell 43, one heatmap). A teaching illustration: three small scatter plots (r = 0.9, 0.0, -0.8) drawn with matplotlib from random data (`np.random.multivariate_normal`) to show what the numbers look like. For the data: `df[metric_features].corr()`.

---

## Q9.2 Why compare Pearson with Spearman? (cell 43, table)

**Question.** "Why does `lifetime_value` vs `tenure_days` show 0.13 in the heatmap but 0.93 here?"

**Idea in plain words.** Pearson looks for a straight line and is thrown by a few huge values. Spearman uses ranks only. If two variables rise together steadily, but a handful of extreme values flatten the straight-line fit, Pearson stays low and Spearman is high. The size of the gap between the two (`|spearman| - |pearson|`) tells us where Pearson is hiding a relation.

**How.**
- `spear = df[metric_features].corr(method="spearman")`.
- `pairs = pd.concat([corr.where(~mask).stack(), spear.where(~mask).stack()], axis=1, keys=["pearson","spearman"])`: `corr.where(~mask)` keeps the lower triangle; `.stack()` turns the grid into a list of pairs; the two lists are put side by side.
- `pairs["gap"] = pairs["spearman"].abs() - pairs["pearson"].abs()`.
- The table shows the 8 pairs with the largest |pearson|, and the 4 pairs with the largest gap.

**What we saw.**

| pair | pearson | spearman | gap |
|---|---|---|---|
| entitled_visits_last_period, plan_days_per_week | 0.91 | 0.88 | -0.02 |
| actual_visits_last_period, total_visits | 0.76 | 0.82 | 0.07 |
| avg_weekly_visits, total_visits | 0.67 | 0.75 | 0.08 |
| entitled_visits_last_period, tenure_days | 0.66 | 0.71 | 0.04 |
| actual_visits_last_period, avg_weekly_visits | 0.66 | 0.93 | 0.27 |
| total_visits, tenure_days | 0.59 | 0.77 | 0.17 |
| tenure_days, plan_days_per_week | 0.57 | 0.49 | -0.08 |
| n_renewals, tenure_days | 0.55 | 0.59 | 0.04 |
| lifetime_value, tenure_days | 0.13 | 0.93 | 0.80 |
| lifetime_value, entitled_visits_last_period | 0.12 | 0.79 | 0.67 |
| lifetime_value, total_visits | 0.15 | 0.77 | 0.62 |
| lifetime_value, n_renewals | 0.07 | 0.59 | 0.52 |

**What it means.** The biggest finding of the section: value grows steadily with tenure (rho 0.93), but a handful of very large values flatten the straight-line measure to 0.13. Reading only the Pearson heatmap, value would look unrelated to everything. For D2: treat the skew (log or rank) before trusting correlation-based reasoning or distances.

**Why this decision.** Both measures are shown on purpose. Opposite choice: use only Pearson (misses the value structure) or only Spearman (misses nothing but is less familiar). The course view: Pearson sees only linear relations.

**Check that it worked.** Consistency: the same 0.93 shows up again in the rank-correlation heatmap of cell 55 (Q11.1), computed in a different way (`rank().corr()`), so it is not an accident of one function.

**Picture idea.** Redraw (matplotlib): two scatter plots of the same pair `tenure_days` vs `lifetime_value`, the left on raw axes with the Pearson line (flat, r = 0.13, extreme points visible high above) and the right on ranks (`rank(pct=True)` for both) showing a clear rising band (rho = 0.93). Computation from `data/acdc_members.csv` after the cleaning. The existing hexbin (cell 44, left) is a partial version (see Q9.3).

---

## Q9.3 What do the actual points look like? (cell 44, hexbin)

**Question (comment).** "Where two variables are summarised by one number, look at the points (a hexbin beats a scatter on dense data)."

**Idea in plain words.** A correlation number can hide the shape. We draw the points. With 15,000 points a normal scatter becomes a blob, so we count points in hexagonal cells and colour by the count (on a log scale, so rare and common hexagons are both visible).

**How.** `ax.hexbin(x, y, gridsize=35, cmap="viridis", mincnt=1, bins="log", extent=(...))`: `gridsize=35` hexagons across; `mincnt=1` draws only non-empty hexagons; `bins="log"` colours by log10 of the count; `extent` limits the view from the 0.1% to the 99% quantile of each variable, so the extreme tail does not squash the picture. Three pairs: tenure_days vs lifetime_value, avg_weekly_visits vs lifetime_value, entitled vs actual visits. Missing values are dropped with `.dropna()`.

**What we saw.** One picture, three panels.
- `lifetime_value` vs `tenure_days`: a rising band from the bottom left to the top right, wide but clear. Value grows with tenure. A few hexagons sit below 0 (the negative values) and a few at high value with tenure near 0.
- `lifetime_value` vs `avg_weekly_visits`: no clean line. There are horizontal bands: a bright band at low value (about 300-1,000) across 0 to 5 visits per week, and plateaus around 5,000-15,000. The visits seem to cluster in groups (about 0 to 1, about 2, about 4 to 5).
- `actual_visits` vs `entitled_visits`: a triangle (actual rarely exceeds entitled), and vertical stripes at entitled of about 17, 26, 43 and 61. The stripes are the plan lengths: entitlement is set by the plan (entitled visits are 17.4, 26.1, 43.5 and 60.9, which is 2, 3, 5 and 7 days a week times 8.7; 26.09 is the median in cell 38 and 17.4 and 43.5 are the 25% and 75% marks in cell 6, so the factor 8.7 is our reading, not printed), which is why it correlates 0.91 with plan length.

**What it means.** Value rises with tenure (a relationship worth keeping), the bands in the second panel suggest groups of members, and the third panel confirms entitlement is a plan constant. The bands are a hint that clustering may find structure, but we do not claim more.

**Why this decision.** Always look at the points when you summarise a relationship with one number. The axis limit at the 99% quantile is a presentation choice; it hides the top 1% (the 46 members above 100,000 are not visible).

**Check that it worked.** Not applicable.

**Picture idea.** Existing chart (cell 44). To teach hexbin, a TikZ drawing of a scatter plot with a hexagonal grid on top and a few hexagons coloured by count.

---

## Q9.4 How do categories relate to each other? (cell 45)

**Question (comment).** "Categorical against categorical: proportions, not counts (counts mislead when group sizes differ)."

**Idea in plain words.** Comparing counts would just show that big groups are big. Comparing the share within each group answers "within private_office, what share is active?". Each bar sums to 100%.

**How.** `pd.crosstab(df[a], df[b], normalize="index")` builds a cross-table where each row sums to 1 (`normalize="index"` divides by the row total). `ct.plot.barh(stacked=True)` draws each row as one stacked bar. For tiers, `reindex(tier_order)` orders them. Three pairs: tier x is_active, industry x is_team_account, country x tier.

**What we saw.** One picture, three panels (values read from the picture, so approximate).
- is_active within tier: share with no end date rises with tier level, but not smoothly. Roughly: hot_desk 0.13, flex 0.20, dedicated_desk 0.57, full_time 0.38, private_office 0.45. (Orange = True = active.)
- is_team_account within industry: all industries about 0.27 to 0.32 team. No industry is very different.
- plan_tier within country: Portugal has the largest share of hot_desk (about 0.38) and the smallest of private_office; the other countries have more private_office and dedicated_desk.

**What it means.** Premium tiers are more often still active (members stay longer on them). Industry does not tell us the account type, and the later eta-squared table (Q11.2) agrees: industry and account type explain almost nothing. Country shows a small difference mostly driven by Portugal.

**Why this decision.** Proportions are the honest way to compare groups of different sizes. Opposite choice: raw counts (misleading). Because these are read from a picture and not printed, to quote exact numbers, recompute the cross-tables.

**Check that it worked.** Not applicable.

**Picture idea.** Existing chart (cell 45). For one clear message, redraw only the first panel with exact percent labels from `pd.crosstab(df.plan_tier_clean, df.is_active, normalize="index")`.

---

## Q9.5 Is behaviour just a function of the tier? (cell 46)

**Question (comment).** "Numeric against category, as small multiples: the same measures for every tier, on one comparable scale." "One table: is behaviour a function of the tier alone?"

**Idea in plain words.** Small multiples: the same chart repeated, once per measure, so the eye compares like with like. For each measure, five boxplots, one per tier. If every measure simply climbs with the tier, the tier would explain everything and a segmentation by tier would be enough. The table gives the medians.

**How.** `sns.boxplot(data=df, x="plan_tier_clean", y=col, order=tier_order, showfliers=False)`: `showfliers=False` hides the outlier dots so the boxes are readable (the outliers were discussed in Q8.2). `groupby("plan_tier_clean")[measures + ["uses_print"]].median().reindex(tier_order)` gives the median of each measure per tier.

**What we saw.** Median per tier:

| tier | lifetime_value | avg_weekly_visits | tenure_days | recency_days | n_renewals | meeting_room_hours | uses_print |
|---|---|---|---|---|---|---|---|
| hot_desk | 352.56 | 0.96 | 80.0 | 16.0 | 0.0 | 0.0 | 0.0 |
| flex | 1,853.49 | 1.89 | 263.0 | 10.0 | 0.0 | 0.0 | 0.0 |
| dedicated_desk | 10,991.92 | 3.86 | 811.0 | 5.0 | 2.0 | 1.2 | 0.0 |
| full_time | 5,812.08 | 1.62 | 523.0 | 14.0 | 1.0 | 0.0 | 0.0 |
| private_office | 21,488.02 | 1.04 | 911.0 | 7.0 | 2.0 | 0.0 | 0.0 |

**What it means.**
- Value follows the tier with one exception in the order: full_time (5,812) is below dedicated_desk (10,992), though full_time is listed as more premium. Tenure follows the same pattern (full_time 523 below dedicated_desk 811).
- Visits do not follow the tier: private_office has the lowest weekly visits of the premium tiers (1.04), dedicated_desk the highest (3.86). So behaviour is not a function of the tier. This is the argument for a behaviour perspective in D2.
- Table care: medians of 0 for meeting_room_hours and uses_print hide that some tiers use them heavily (the boxes show dedicated_desk with a wide spread). A median of 0 only says that more than half use none.

**Why this decision.** Use boxes without outlier dots to read the pattern. Caveat in the notebook: tier and tenure are linked, so part of a "tier effect" may be a tenure effect (Q9.7).

**Check that it worked.** Not applicable.

**Picture idea.** Existing chart (cell 46). A cleaner teaching picture: one panel, `avg_weekly_visits` by tier as a dot-and-whisker chart (median and 25-75% range) next to `lifetime_value` by tier, to show that value climbs while visits do not. From `df.groupby('plan_tier_clean')`.

---

## Q9.6 Do active and ended members behave differently? And is "active" the same as "engaged"? (cell 47)

**Question (comment).** "Value vs behaviour vs lifecycle: do active and ended members behave differently?"

**Idea in plain words.** Compare the median of key variables for members with no end date (`is_active` True) and those with an end date (False). Then check the claim that "active" does not mean "engaged": count active members who have not swiped for more than 180 days.

**How.** `df.groupby("is_active")[cols].median().round(1)`. `stale = df["is_active"] & (df["recency_days"] > 180)`; `stale.sum() / df["is_active"].sum()` is the share of active members with a gap above half a year.

**What we saw.**

| is_active | tenure_days | recency_days | avg_weekly_visits | actual_visits_last_period | n_renewals | lifetime_value |
|---|---|---|---|---|---|---|
| False (ended) | 248.5 | 10.0 | 1.7 | 13.0 | 0.0 | 1,426.2 |
| True (active) | 583.0 | 19.0 | 0.8 | 4.0 | 1.0 | 4,563.5 |

Printed: 847 of 3,875 members with no end date (21.9%) have not swiped in 180+ days.

**What it means.** Active members have been around longer, are worth more, but visit less (0.8 per week vs 1.7, last-period visits 4 vs 13). Over one in five "active" members has not been seen for six months, so "no end date" is not "engaged". For the lifecycle perspective, recency matters more than the end-date flag.

**Caution.** Recency of ended members is measured to their end date, not the extract date (Open points, item 2), so the 10 vs 19 days comparison is not like for like.

**Why this decision.** Evidence for the statement "is_active is not engaged" (carried to D2 in Q15.1). Opposite choice: define engagement from the end date alone, which this table rejects.

**Check that it worked.** The 847 and 3,875 are printed; 3,875 is 25.6% of 15,109.

**Picture idea.** Redraw (matplotlib): histogram of `recency_days` for active members only, log y-axis, with a vertical line at 180 days; the area to the right is the 847 "stale" members. Computation on the cleaned data: `df[df.is_active].recency_days`.

---

## Q9.7 What cautions apply before we call anything a segment? (cell 48)

**Question.** "Selection bias, spurious patterns, correlation is not causation. What is each one about?"

**Idea in plain words.**
- **Selection bias**: the file holds ACDC's members only, so any clusters describe our members, not the market. The extract is a snapshot, so "no end date" does not mean engaged.
- **Spurious patterns**: we look at many pairs (91 correlation pairs in the heatmap); by chance some look strong. We only trust relations that also make business sense (tenure and value, entitlement and actual use).
- **Correlation is not causation**: higher tiers have higher value, but tier and tenure are linked, so a "tier effect" could partly be a tenure effect.

**How, what we saw.** Markdown only. The `lifetime_value` and `tenure_days` finding (r = 0.13, rho = 0.93) is restated here.

**Why this decision.** The guide asks us to be honest about how far we can trust the data. These cautions limit the claims we make in the hypotheses (Q14).

**Check that it worked.** Not applicable.

**Picture idea.** TikZ: three small icons, a snapshot photo (selection bias: "only our members"), a dice with many pairs (spurious), and a triangle tier-tenure-value with arrows (tier and tenure both point to value: confounding). Not data-based.
