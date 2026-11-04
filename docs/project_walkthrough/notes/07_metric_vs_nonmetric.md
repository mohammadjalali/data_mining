# 07. Metric and non-metric variables (notebook section 6, cells 34-35)

---

## Q7.1 Which variables are metric, which are not, and why does the split matter? (cell 35)

**Question.** "What is the difference, and why are there three lists?"

**Idea in plain words.** A **metric** variable is a number where differences and averages mean something (age, days, euros). A **non-metric** variable is a label or a yes/no (tier, country, uses_print). The split decides which charts and treatments apply: metric variables get histograms, boxplots and correlations; non-metric ones get counts and cross-tables. Averaging a country makes no sense, and a correlation with plan tier is not a number we can read.

**How.** Three Python lists are written by hand, then lengths printed: `len(metric_features)` etc.

- `metric_features` (14): `age`, `n_colleagues_on_account`, `plan_days_per_week`, `tenure_days`, `recency_days`, `total_visits`, `avg_weekly_visits`, `entitled_visits_last_period`, `actual_visits_last_period`, `meeting_room_hours`, `event_space_hours`, `guest_passes_issued`, `n_renewals`, `lifetime_value`.
- `flag_features` (9): the `uses_*` yes/no add-on flags (meeting rooms, event space, guest passes, print, mail handling, phone booths, day passes, storage, bike locker).
- `categorical` (6): `plan_tier_clean`, `gender_clean`, `country_clean`, `industry_clean`, `is_team_account`, `is_active`.

**What we saw.** Printed: `14 metric | 9 yes/no add-on flags | 6 categorical`.

**Grey areas worth knowing (judgement calls).**
- `plan_days_per_week` is numeric, but takes only four values (2, 3, 5, 7) and is tied one-to-one to the tier. It is treated as metric.
- `n_colleagues_on_account` and `n_renewals` are small counts, treated as metric.
- `plan_tier_clean` has an order (hot_desk < flex < dedicated_desk < full_time < private_office), so it is ordinal; the notebook treats it as a category and uses `tier_order` for display.

**Why this decision.** Binary flags are not placed with the metric group because their mean (a share) and their distance behave differently (Q15.1, "binary features need a suitable distance"). Opposite choice: treating the flags as metric is common practice and works with z-scores, but they carry a different kind of information from the numeric variables.

**Check that it worked.** The counts 14 + 9 + 6 = 29 variables, plus `member_id`, the dates and the raw label columns. Not all columns appear in any list, because dates are only used to build `tenure_days` and `recency_days`.

**Picture idea.** TikZ tree: "Variable" splits into "Metric" (ratio and interval, with age, days, euros) and "Non-metric" (nominal: country; ordinal: tier; binary: add-on flags), with the counts 14, 9, 6 in boxes. Not data-based.
