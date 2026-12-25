# 04. Applying the repairs, checking them, and the missing-data question (notebook section 4, cells 22-29)

Principle of this part: repair only what the other columns let us repair with certainty. Anything that needs a statistical guess (a median, a ratio) is left missing and flagged. Imputation is a Deliverable 2 choice because it depends on the model, so we compare simple options there.

Words used below:
- **Repair**: put the right value back because another column proves it.
- **Set to missing (NaN)**: we know it is wrong but not what is right.
- **Flag**: add a True/False column that says "this row is odd" but do not change the value.

---

## Q4.1 What is the decision table (Decisions 4 to 8) and how do we read it? (cell 22)

**Question.** "The table has 'Decision', 'Reason' and 'Opposite choice would be justified if'. Why the last column?"

**Idea in plain words.** Every data decision needs its evidence, its reason and the condition under which we would decide the other way. The last column is how we show we thought about the alternative, and is what you say if someone in the oral defence asks "why not the opposite?".

**How.** Markdown only. Rows are listed again here with pointers to the entries that explain them.

| issue | decision | explained in |
|---|---|---|
| 999, negatives in `days_since_last_visit` | replace by `recency_days` | Q4.2 |
| `lifetime_value` = 0 | set to missing | Q3.5, Q4.9 |
| plan length 0 or 9 | restore from tier | Q3.7, Q4.4 |
| `n_colleagues_on_account` = -1 | 0 for individuals, missing for teams | Q4.6 |
| negative counts, hours above limit, entitlement 0, age outside 16-100 | set to missing | Q4.7, Q4.8 |
| `lifetime_value` < 0 (82 members) | keep | Q3.6 |
| extreme visit frequency, start on first record day, dates out of order | flag, do not change (except tenure NaN where end < start) | Q4.3 |

**What we saw.** Not applicable (text).

**Why this decision.** See the table. Note that total_visits repair (Q4.5) is not in this table.

**Check that it worked.** Q4.10.

**Picture idea.** TikZ three-bucket diagram (Repair, Set to missing, Flag or keep), each bucket listing its variables with the counts from the rule chart (Q3.1).

---

## Q4.2 How is `recency_days` built? (cell 23)

**Question.** "Why drop `days_since_last_visit` and make `recency_days`?"

**Idea in plain words.** Recency is "how long since the member last came", and low recency is good for engagement. The original column has a placeholder (999), negative values (56), and, in the notebook's words, a different meaning per status. We replace it by one definition computed from dates, which we verified agrees with the original 98% of the time (Q3.4).

**How.**
- `expected_recency.clip(lower=0)`: values below 0 become 0. (`clip` limits values to a range.)
- `.where(df["last_badge_swipe"].notna())`: keep the number only where the swipe date exists, otherwise NaN. In this data the swipe date is never missing, so this changes nothing but is safe.
- `df.drop(columns=["days_since_last_visit"])` removes the old column once the new one exists.

**What we saw.** `recency_days` summary: median 11.0 and mean 39.69 (cell 38), max 1,212, skew 5.12. After the repair, `recency_days < 0`: 0 members (cell 24). Median recency of active members is 19.0 days and of ended members 10.0 days (cell 47). By group: active mean 86.05, ended mean 23.70 (our rerun).

**Things to notice.** (1) Because the code uses `membership_end` for ended members, their recency is "days between last swipe and the day they left", which is not the same as "days before the extract" for active members. (2) `clip(lower=0)` silently sets recency to 0 for the 240 members whose swipe is after the end/extract date. See Open points, items 2 and 7.

**Why this decision.** One definition for all members beats two meanings in one column. Opposite choice: keep the reported column if recomputation disagreed with it for valid rows, which it does not (98% within 1 day).

**Check that it worked.** "recency_days < 0: 0" (this is guaranteed by `clip`, so it is a weak check).

**Picture idea.** Histogram (matplotlib) of `recency_days` split by `is_active`, from `data/acdc_members_analysis_ready.csv` (the notebook's export) or recomputed from the CSV; x-axis log or capped at 400 days, one-sided, no grid. Shows the long right tail and the two groups. The notebook has no chart of this variable alone; it appears in the histogram grid of cell 37 (Q8.1) as the 5th panel.

---

## Q4.3 Which odd rows do we flag but not change? (cell 23)

**Question.** "What are `dates_inconsistent`, `start_censored`, `visits_extreme`, and why keep those rows?"

**Idea in plain words.** Some rows are odd but we cannot prove which value is wrong, or the oddness is a limit of the file. Deleting or editing them would be a guess. A flag keeps them and lets Deliverable 2 rerun the clustering without them to see if results change.

**How.**
- `dates_inconsistent = rules["membership_end < membership_start"] | rules["last_badge_swipe after end/extract date"]`: `|` is "or" between two masks.
- `start_censored = rules["membership_start on the first day..."]`.
- `visits_extreme = rules["avg_weekly_visits > 7 ..."]`.
- `df.loc[rules["membership_end < membership_start"], "tenure_days"] = np.nan`: one exception. An interval that ends before it starts has no meaningful length, so tenure is missing there. The dates themselves are not touched.

**What we saw.** `{'dates_inconsistent': 240, 'start_censored': 597, 'visits_extreme': 42, 'visits_repaired': 151}` (counted on the raw rows, before copies are dropped). The union for dates is 240, the same size as the "swipe after end" rule alone, so every member whose end is before their start also has a swipe after that end.

**Why this decision.** Evidence: the rule register. Reason: we cannot tell if the start, the end, or the swipe is wrong. Opposite choice: if ACDC confirmed which column is the reliable one, we would repair the other two. `avg_weekly_visits > 7` could be a very heavy (or a corrupt) member; the cell-65 table later shows flagged members are not mainly errors (Q13.4).

**Check that it worked.** The flags are used as columns: `visits_extreme` 42 matches the rule count; `start_censored` 597 matches 597. A note on cell 50: it repeats the tenure line after the duplicates are dropped, and that repeat is wrong (Open points, item 1).

**Picture idea.** TikZ: three timelines. (a) normal: start < last swipe < end; (b) "end before start" with arrows crossing; (c) "start on 2021-01-01" with a hatched region to the left ("history we cannot see"). A data chart: histogram of `membership_start` from the CSV with a spike at 2021-01-01 (597 raw rows).

---

## Q4.4 How do we restore the plan length from the tier? (cell 23)

**Question.** "What is `days_by_tier` and the `mode()[0]`?"

**Idea in plain words.** For each tier we find its usual plan length (using only members whose length is valid), then write that usual length in place of the bad value.

**How.**
- `df[df["plan_days_per_week"].isin(valid_days)]`: keep rows with a valid length. `.isin(list)` is True when the value is in the list.
- `.groupby("plan_tier_clean")["plan_days_per_week"].agg(lambda s: s.mode()[0])`: for each tier, the mode (the most frequent value). `mode()` returns a list of the most common values; `[0]` takes the first one.
- `bad_len = ~df["plan_days_per_week"].isin(valid_days)`, then `df.loc[bad_len, "plan_days_per_week"] = df.loc[bad_len, "plan_tier_clean"].map(days_by_tier)`: for each bad row, look up its tier in `days_by_tier`. If the tier is missing (105 rows), the result is NaN.

**What we saw.** From the cross-table (Q3.7): hot_desk 2, flex 3, dedicated_desk 5, full_time 5, private_office 7. After the repair, "plan_days_per_week not a real plan length: 0".

**Why this decision.** Evidence: the cross-table has exactly one non-zero value per tier among valid lengths. Reason: the tier is certain, so no statistical guess is involved. Opposite choice: if lengths varied inside a tier.

**Check that it worked.** The check table in cell 24: 0.

**Picture idea.** The heatmap from Q3.7 plus an arrow showing the cell (hot_desk, 0) moved into (hot_desk, 2). No new data.

---

## Q4.5 How is `total_visits` repaired, and is it in the table? (cell 23)

**Question.** "I see `broken` and `visits_repaired`, but the decision table has no row for them. What happens to negative visits?"

**Idea in plain words.** If total visits is negative, or is 0 while the weekly average is above 0, the two columns contradict each other. Total visits should be about "weekly average times number of weeks". The code replaces the broken total with that estimate.

**How.**
- `broken = (total_visits < 0) | ((total_visits == 0) & (avg_weekly_visits > 0))`; `&` is "and".
- `df.loc[broken, "total_visits"] = (avg_weekly_visits * days_member[broken] / 7).round()`: weekly average times days divided by 7 (days to weeks), rounded to a whole visit. `days_member` is tenure clipped at 1 day.
- `df["visits_repaired"] = broken` keeps a flag.

**What we saw.** 151 rows (42 negative + 109 zero-with-positive-average). Before: min -112. After: min 1, max 6,530 (cell 26, third panel).

**Why this decision.** The estimate uses only columns of the same row, so it is less of a guess than a median. Our own check (not in the notebook): for the 15,274 members with a positive total, the ratio total_visits / (avg_weekly_visits x tenure / 7) is between 0.99 and 1.01 for the middle half of them (25% to 75%), and within 25% for 97% of members. So the formula really describes the column. For the 42 negative rows, the absolute value does not match the estimate (median ratio 0.27), so a flipped sign is not the explanation, and the formula repair is better than taking the absolute value.

**Caution.** The notebook's intro to the table says that anything needing "a ratio" is left missing. This repair is a ratio. It is also done without a decision-table row, and its validation is not shown in the notebook. See Open points, item 3. The opposite choice (set to missing and impute in D2) is defensible. The flag `visits_repaired` lets Deliverable 2 test both.

**Check that it worked.** "total_visits < 0: 0" after repair.

**Picture idea.** Redraw (matplotlib, hexbin or scatter, log axes): x = `avg_weekly_visits * tenure_days / 7`, y = `total_visits` for the ~15,000 normal members, a line y = x, and the 151 repaired members coloured differently on the line. It shows why the formula is trustworthy. Compute from `data/acdc_members.csv` after parsing dates, using `tenure_days` as defined in Q3.2.

---

## Q4.6 What do we do with `n_colleagues_on_account == -1`? (cell 23)

**Question.** "Why 0 for individuals and missing for teams?"

**Idea in plain words.** -1 is a code for "unknown". An individual account has no colleagues, so its true value is certainly 0. A team account has at least 1 colleague, but we do not know how many, so it stays missing.

**How.** `unknown_team = n_colleagues == -1`. Then `.mask(cond, value)` replaces values where the condition is True: first `.mask(unknown_team & ~is_team_account, 0)` (individual accounts get 0), then `.mask(unknown_team & is_team_account, np.nan)`. `~` means "not".

**What we saw.** 566 members had -1 (3.7%). After the repair, `n_colleagues_on_account == -1`: 0, and 1.0% remain unknown (cell 24).

**Why this decision.** Evidence stated in the notebook: every valid individual account has 0 colleagues and every valid team has at least 1. Opposite choice: if individuals could have colleagues listed.

**Check that it worked.** The rule count is 0; unknown share 1.0%. (The notebook does not print the cross-table `is_team_account` by `n_colleagues` that backs the claim, so the claim is stated, not shown. Open points, item 10.)

**Picture idea.** Redraw: a small cross-table or bar chart of `n_colleagues_on_account` by `is_team_account` from `data/acdc_members.csv`, with -1 shown in a different colour. It should show all valid individuals at 0 and teams from 1 up. TikZ alternative: two boxes (individual, team) with arrows to the value they are allowed.

---

## Q4.7 What happens to the hours and guest-pass columns? (cell 23)

**Question.** "Why the loop over `meeting_room_hours`, `event_space_hours`, `guest_passes_issued`, and why fill with 0?"

**Idea in plain words.** Each amount has a yes/no flag (`uses_meeting_rooms` and so on). If the flag says "does not use" and the amount is missing, the amount is certainly 0. If the amount is impossible (negative, or above 24 hours a day of membership), it is set to missing first.

**How.**
- `df.loc[rules["meeting_room_hours > 24 x days of membership"], "meeting_room_hours"] = np.nan` (32 rows).
- In the loop: `df.loc[df[amount] < 0, amount] = np.nan` makes negatives missing. Then `df.loc[df[amount].isna() & ~df[flag], amount] = 0`: missing and flag False -> 0. The comment in the code says: "flag False: the known values are 0, so a gap means none".

**What we saw.** Before, unknown shares were meeting_room_hours 8.4% and guest_passes_issued 8.2%. After the repairs: 2.9% and 1.4%. Largest `meeting_room_hours` after cleaning: 12,372 (cell 38).

**Why this decision.** The claim "when the flag is False, the known values are 0" is the evidence, but the notebook does not print it. Opposite choice: if non-users sometimes had non-zero hours, filling with 0 would be wrong. A caution: a 24-hour-a-day limit is very generous. A member with 528 days of membership and 12,372 hours (23.4 hours per day) passes. See Open points, item 8.

**Check that it worked.** "negative hours or guest passes: 0".

**Picture idea.** Matplotlib: before/after bars of the missing share for the three columns (8.4% -> 2.9%, 8.2% -> 1.4%, event_space_hours 0% -> 0%). Or a scatter of `meeting_room_hours` against `24 * tenure_days` with the line y = x and the 32 removed points above it.

---

## Q4.8 What about the remaining columns (entitlement, renewals, age, gender, country)? (cell 23)

**Question.** "Are there more repairs hidden in cell 23?"

**Idea in plain words.** Yes, four short ones.

**How and what we saw.**
- `entitled_visits_last_period == 0` -> NaN (10 members). A plan always entitles at least some visits, and 0 would give a division by zero in `utilization_ratio`.
- `n_renewals < 0` -> NaN (66 raw rows; 0.4% unknown after).
- `age < 16 or age > 100` -> NaN (98 + 45 raw rows; 4.5% age unknown after including the original 3.6%).
- `gender_clean` and `country_clean` missing -> the label `"Unknown"`. A missing demographic is a group we can still describe. Industry already has an `Unknown` label in the raw data (640).
- `df.drop(columns=["days_since_last_visit"])`.

**Why this decision.** See the table in Q4.1. Opposite choice for age: if we thought the high ages were a "digit added" error (for example 141 means 41), we could correct them, but the notebook says two groups of errors and no honest simple rule exists.

**Check that it worked.** All the "== 0" lines in cell 24 (Q4.10).

**Picture idea.** The "after" bar of the missing-share chart in cell 28 (left panel) is this exact summary: lifetime_value 18.0%, age 4.5%, meeting_room_hours 2.9%, guest_passes_issued 1.4%, n_colleagues 1.0%, plan_tier 0.7%, n_renewals 0.4%, entitled 0.1%.

---

## Q4.9 What exactly do we do with the two `lifetime_value` oddities? (cell 23)

**Question.** "Why is 0 set to missing but negative kept?"

**Idea in plain words.** Zeros look like ordinary paying members, so they are an unknown amount (Q3.5). Negatives look like credits or refunds on short memberships (Q3.6), a real amount. So one oddity becomes missing, the other stays.

**How.** `df.loc[df["lifetime_value"] == 0, "lifetime_value"] = np.nan`. No change to negatives.

**What we saw.** `lifetime_value` unknown: 18.0% after cleaning (cell 24). Range before and after in cell 26 (fourth panel): min -13,440 / max 3,371,260 both before and after; the box moves up (median about 1,653 after, because the zeros are gone from the data).

**Why this decision.** See the decision table. Consequence for clustering: the value perspective has 18% unknown, the largest gap, so it deserves the most careful fill-in in D2. Also: a log transform needs positive values, so negatives need a signed log or a shift (cell 70).

**Check that it worked.** "lifetime_value == 0: 0".

**Picture idea.** The fourth panel of cell 26. Also a histogram of `lifetime_value` with the symlog x-axis (matplotlib `plt.xscale("symlog", linthresh=10)`) from `data/acdc_members.csv`, with the raw zero spike at 0 (1,743 members) drawn in a lighter colour to show what was removed.

---

## Q4.10 Did the repairs do what we claimed? (cell 24)

**Question.** "What does the check table prove?"

**Idea in plain words.** We re-run the rules on the repaired table and count members that still break them. Zero means every repaired rule is satisfied. Then we list what became unknown instead.

**How.** `after = {rule: mask}` repeats the repaired masks; `pd.Series({k: int(v.sum()) ...})` counts them. The second block takes `isna().mean()` over eight columns, multiplies by 100 and shows only columns above 0.

**What we saw.**

| rule | members still breaking it |
|---|---|
| plan_days_per_week not a real plan length | 0 |
| entitled_visits_last_period == 0 | 0 |
| total_visits < 0 | 0 |
| n_renewals < 0 | 0 |
| n_colleagues_on_account == -1 | 0 |
| negative hours or guest passes | 0 |
| lifetime_value == 0 | 0 |
| age < 16 or > 100 | 0 |
| recency_days < 0 | 0 |

Unknown now (%): age 4.5, plan_tier_clean 0.7, entitled_visits_last_period 0.1, n_renewals 0.4, n_colleagues_on_account 1.0, meeting_room_hours 2.9, guest_passes_issued 1.4, lifetime_value 18.0.

**Why this decision.** A fix is not finished until a check shows it worked. Weak spot: some checks are true by construction (`recency_days < 0` after `clip(lower=0)`, `lifetime_value == 0` after setting to NaN), so they test the code, not the data. The informative parts are the share unknown and the before/after picture below.

**Check that it worked.** This cell is the check. Rows are unchanged: 15,465 (the duplicates are handled after, in file 05).

**Picture idea.** A before/after bar chart of "members breaking each rule" (before = counts from Q3.1, after = 0), drawn in matplotlib with the "before" bar grey and the "after" bar at zero. From the rule masks over `data/acdc_members.csv`.

---

## Q4.11 What did the repairs do to the distributions? (cells 25-26)

**Question.** "How do I read this four-panel boxplot with a strange y-axis?"

**Idea in plain words.** For four variables, we draw the boxplot before and after the repairs, side by side. A boxplot shows the middle half of the values as a box, the median as a line in it, whiskers up to 1.5 IQR beyond the box and dots for the rest. The y-axis is "symlog": linear close to 0 and logarithmic farther away, so we can show both a value of 5 and a value of 3 million and still show negatives.

**How.**
- `before_ltv` repeats the euro/comma stripping on `df_original` so lifetime_value has a "before" version.
- For each variable, `pd.concat([...before..., ...after...])` builds a long table with a `version` column, drawn with `sns.boxplot(x="version", y="value")`.
- `ax.set_yscale("symlog", linthresh=10)` makes the axis linear between -10 and 10 and log outside (`linthresh` = linear threshold). Age keeps a normal axis.
- The title prints min and max before and after.

**What we saw.**

| variable | before (min / max) | after (min / max) |
|---|---|---|
| age | 1 / 149 | 18 / 93 |
| meeting_room_hours | -57 / 41,220 | 0 / 12,372 |
| total_visits | -112 / 6,530 | 1 / 6,530 |
| lifetime_value | -13,440 / 3,371,260 | -13,440 / 3,371,260 |

Printed line: members kept: 15,465 of 15,465 rows (no member was dropped for a bad value).

**How to read it.** Age: the cloud of dots at 131-149 and at 1-9 disappears. Hours: the negative dots vanish and the median line moves to 0. Total visits: the negative whisker vanishes. Lifetime value: the box moves up, because the zeros are no longer pulling the lower quartile down. The long tails stay on purpose: they are skew, not errors (file 08).

**Why this decision.** Evidence for "the repairs did what we said" should be visual as well as numerical. The "no member was dropped" line is the promise that cleaning did not shrink the sample.

**Check that it worked.** The titles' min and max show no impossible values remain. Note that `lifetime_value` min is still negative by choice, and `meeting_room_hours` still has a maximum of 12,372 (Open points, item 8).

**Picture idea.** Already in cell 26. Optionally a "slope graph" per variable from the table above (matplotlib, two points per variable joined by a line, before and after min and max).

---

## Q4.12 Is the missing data random? (cells 27-29)

**Question.** "What are MCAR, MAR and MNAR and what does the heatmap prove?"

**Idea in plain words.** The right way to fill gaps depends on why they are missing:
- **MCAR** (missing completely at random): the gap has nothing to do with anything, for example a random typing slip.
- **MAR** (missing at random given other columns): the gap depends on something we observe (for example older members skip a question).
- **MNAR** (missing not at random): the gap depends on the missing value itself (for example very high-value members hide their value).
If different columns are missing together for the same members, one process caused it, and filling each column separately would be wrong. We test two things: do the gaps co-occur, and does missingness of `lifetime_value` depend on status?

**How.**
- `gaps = df[[8 columns]].isna()`: a table of True/False, True where a value is missing.
- Left panel: `gaps.mean().mul(100).sort_values().plot.barh()`: percentage of members with a gap per column.
- Right panel: `gaps.corr()` is the correlation between the True/False columns (for two yes/no variables Pearson correlation is called phi). `mask=np.triu(...)` hides the upper half (it repeats the lower half), `vmin=-1, vmax=1, center=0` fix the colour scale so a small value is not made to look big.
- `df.groupby("is_active")["lifetime_value"].apply(lambda s: s.isna().mean())`: the share of missing lifetime values for ended members (`False`) and active members (`True`).

**What we saw.** Left panel: lifetime_value 18.0%, age 4.5%, meeting_room_hours 2.9%, guest_passes_issued 1.4%, n_colleagues 1.0%, plan_tier_clean 0.7%, n_renewals 0.4%, entitled 0.1%. Right panel: all off-diagonal values are 0.0 or -0.0 (the colour is the faintest pink). Printed: lifetime_value missing, ended 17.7% (`False: 0.177`), active 18.8% (`True: 0.188`).

**What it means.** Gaps do not occur together (all correlations about 0), so there is no single "bad record" process behind them. The rate of missing `lifetime_value` is nearly the same for active and ended members. That is consistent with MCAR (or at least not related to status), but it cannot prove it. In particular, MNAR (depends on the missing value itself) cannot be tested with the data we have.

**Why this decision.** Decide the fill-in method later (D2), but use the evidence now: since gaps look unrelated, a simple fill-in per column is acceptable, still compared with a second method in D2. Opposite choice: if gaps co-occurred (correlations well above 0), fill the columns jointly (for example k-NN imputation, which looks at similar members) or treat the "missing" pattern as a feature.

**Check that it worked.** The numbers above. A caveat: most gaps in these columns were created by our own repairs (for example the 1,743 zeros), so "random" mostly describes where the original errors fell.

**Picture idea.** The notebook chart (cell 28, two panels). Possible TikZ add-on: three small diagrams of MCAR, MAR and MNAR (grid of members, grey squares = missing, with a second variable as colour). For a data-based picture: bar chart of `lifetime_value` missing rate by `plan_tier_clean` and by `is_active`, from the repaired table. Bars of similar height support the "unrelated" reading.
