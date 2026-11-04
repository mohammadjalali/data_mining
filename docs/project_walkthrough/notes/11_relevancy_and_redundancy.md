# 11. Which variables matter for segmentation? (notebook section 10, cells 54-56)

Two principles for choosing features:
- **Relevancy**: does the variable help tell members apart for the task?
- **Redundancy**: does it carry the same information as another variable we already use?

Keep the relevant, drop the redundant. Both are checked here without any clustering.

---

## Q11.1 Which numeric variables repeat each other (redundancy)? (cell 55, left panel and second table)

**Question.** "Why rank correlation, and what is the heatmap telling us?"

**Idea in plain words.** If two variables move together almost perfectly, one adds little. We measure this with Spearman (rank) correlation, because the variables are skewed (Q9.2) and Pearson would be fooled by the tails.

**How.** `df[num_cols].rank().corr()`: replace every value by its rank, then take the ordinary Pearson correlation of the ranks. This is exactly Spearman's rho. `num_cols` are 10 variables: lifetime_value, tenure_days, plan_days_per_week, addon_breadth, n_renewals, total_visits, avg_weekly_visits, utilization_ratio, recency_days, age. The heatmap is annotated everywhere here (`annot=True, fmt=".2f"`), lower triangle only.

**What we saw.** Rank correlations (from the picture and the second table):

| | lifetime_value | utilization_ratio |
|---|---|---|
| tenure_days | 0.93 | 0.11 |
| plan_days_per_week | 0.61 | -0.14 |
| addon_breadth | 0.52 | 0.20 |
| n_renewals | 0.59 | 0.14 |
| total_visits | 0.77 | 0.60 |
| avg_weekly_visits | 0.29 | 0.84 |
| recency_days | -0.20 | -0.70 |
| age | 0.01 | -0.01 |

Other cells read from the heatmap: tenure_days with total_visits 0.77, total_visits with avg_weekly_visits 0.75, avg_weekly_visits with recency_days -0.71, total_visits with recency_days -0.56, total_visits with addon_breadth 0.48, tenure_days with n_renewals 0.59. (The table printed by the cell is only the two columns above, not the whole matrix.)

**What it means.**
- `lifetime_value` follows tenure (0.93), then total visits (0.77), plan length (0.61), renewals (0.59), add-ons (0.52). Age is unrelated (0.01).
- `utilization_ratio` follows weekly visits (0.84) and recency (-0.70, more recent means more usage). It is almost unrelated to value (0.09) and to tenure (0.11).
- The pair `entitled_visits_last_period` and `plan_days_per_week` (Pearson 0.91, Spearman 0.88, Q9.2) is the one clearly redundant pair: the entitlement is set by the plan. It is not in `num_cols`, so it is not in this picture.
- Redundancy is not only "above 0.9": `utilization_ratio` and `recency_days` (-0.70) are related but not the same thing, so both are kept for now.

**Why this decision.** Keep one of each redundant pair, keep others while they carry a different idea. Opposite choice: drop at a lower threshold (|r| above 0.7) if the clustering turned out unstable.

**Check that it worked.** Not applicable (it is a selection input). The same 0.93 appears in Q9.2.

**Picture idea.** Existing chart (cell 55 left). A re-draw as a network or ordering: sort `num_cols` by hierarchical clustering of `1 - |rho|` (matplotlib/seaborn `clustermap`) so that groups of related variables sit together (value-tenure-visits, usage-recency). From `df[num_cols].rank().corr()`.

---

## Q11.2 Which categories explain value and usage (relevancy)? (cell 55, right panel and first table)

**Question.** "What is `eta2`, and why is it computed on ranks?"

**Idea in plain words.** Eta squared answers: "how much of the variation in a number is explained just by knowing the group?". It is 0 if the groups have the same average (grouping tells you nothing) and 1 if every member of a group has the same value and groups differ. We use ranks of the number, so the huge values of `lifetime_value` do not dominate (same reason as in Q11.1).

**How.**
```
d = pd.DataFrame({"g": group, "y": y.rank()}).dropna()
eta2 = ((group mean of y - overall mean of y) ** 2).sum() / ((y - overall mean of y) ** 2).sum()
```
- `d.groupby("g")["y"].transform("mean")` gives every member the average rank of its group.
- The top part (between-group sum of squares) measures how far the group averages are from the overall mean. The bottom part is the total spread. The ratio is the share of the spread that is "between groups".
- `cats` has seven groupings: plan tier, active/ended, tier x status (the two combined as text), country, industry, account type, gender. The result is computed for two targets: `lifetime_value` and `utilization_ratio`.

**What we saw.**

| grouping | lifetime_value | utilization_ratio |
|---|---|---|
| plan tier | 0.40 | 0.04 |
| active / ended | 0.01 | 0.07 |
| tier x status | 0.43 | 0.14 |
| country | 0.04 | 0.00 |
| industry | 0.04 | 0.02 |
| account type | 0.00 | 0.00 |
| gender | 0.00 | 0.00 |

**What it means.**
- Value is mostly plan tier (40%) and tier with status (43%).
- Usage is a separate dimension: tier alone explains 4% and status alone 7%, but tier combined with status explains 14%, because active dedicated_desk and full_time members hardly use their plan (Q10.6). The combination matters even though each part is weak (an "interaction").
- Demographics are weak: gender and account type explain nothing, country and industry 4% of value.

**Why this decision.** Variables that explain almost nothing about how members differ (country, industry, gender, age, account type) are candidates to leave out of the clustering and use only to describe the groups afterwards. Opposite choice: keep them if marketing needs demographic segments; then use a distance suited to categories.

**Check that it worked.** Sanity check: `gender` and `account type` come out at 0.00, which is what we would expect for variables with no link to the money columns.

**Picture idea.** Existing chart (cell 55 right: horizontal bars, two colours). Teaching picture: TikZ or matplotlib with two toy datasets, one where group means differ a lot (eta squared near 0.8) and one where they overlap (near 0), drawn as strip plots with group mean lines. For real numbers: boxplots of the rank of `lifetime_value` by tier (cell 46 is similar on raw values).

---

## Q11.3 What do we keep and what do we leave out? (cell 56)

**Question.** "What is the final reading of section 10?"

**Idea in plain words (the notebook's first reading, for the group to rewrite).**
- **Describe how members differ** (candidates for clustering): `lifetime_value`, `tenure_days`, `utilization_ratio`, `recency_days`, plan tier, `addon_breadth`, `n_renewals`.
- **Describe who they are** (descriptive only): country, industry, gender, age, account type.
- **Redundant**: keep one of `entitled_visits_last_period` and `plan_days_per_week` (0.91).

**How, what we saw.** Markdown plus numbers from Q11.1 and Q11.2.

**Why this decision.** Fewer, relevant variables per perspective are better than all variables at once (Q12.3). Opposite choice: cluster on everything and let the algorithm sort it out, which risks noise dimensions.

**Check that it worked.** The choice is consistent with section 8 (tier alone does not explain behaviour) and with section 11 (age gets the largest share of z-scored distance, 15%, although it is unrelated to value, so it should not be in a value perspective).

**Picture idea.** TikZ: three perspective boxes (Value, Behaviour, Lifecycle) filled with the "differ" variables, and one grey box "descriptive only" outside, with the eta squared values beside demographics. Not data-based.
