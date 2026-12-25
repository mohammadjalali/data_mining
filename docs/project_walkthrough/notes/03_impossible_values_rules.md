# 03. Impossible values and placeholders: the rules and the three follow-up questions (notebook section 4, cells 18-22)

Section 4 is long. It is split in three notes: this one (find problems and decide), file 04 (apply the repairs and check them), file 05 (duplicates).

Idea of the whole section: a strange value is not automatically a wrong one. We write each plausibility rule as a yes/no test over all members, count how many break it, and only then decide to repair, flag or keep.

---

## Q3.1 How do we find impossible values "with rules, not by eye"? (cell 19)

**Question.** "What is the `rules` dictionary and what does the bar chart show?"

**Idea in plain words.** Each rule is a sentence like "age is below 16" turned into a True/False column over all rows. Counting the Trues gives how many members break the rule. Thresholds come from the data dictionary and common sense (a person is 16 to 100, a member visits at most once a day, a day has 24 hours). Where a threshold is a judgement, the notebook says so.

**How.**
- `rules = {name: boolean Series}`. Each value is a mask: a column of True/False, one per member. Example: `df["age"] < 16`. Comparing with NaN gives False, so missing values never "break" a rule.
- `register = pd.Series({k: int(v.sum()) ...}).sort_values()`: `v.sum()` adds the Trues, so it is a count.
- `register.plot.barh()` draws horizontal bars; `ax.text` writes the count and percent next to each bar.
- `any_issue = pd.concat(rules.values(), axis=1).any(axis=1)`: stack all masks as columns, then `.any(axis=1)` is True if the row breaks at least one rule.
- `valid_days`: `plan_days_per_week.value_counts(normalize=True).loc[lambda s: s > 0.01].index`. Normalised counts are shares; we keep the plan lengths that appear in more than 1% of members. That defines what a "real" plan length is without typing it by hand. Result (from the cross-table in Q3.7): 2, 3, 5 and 7.
- `days_member = tenure_days.clip(lower=1)`: tenure but never below 1 day, so we never multiply by 0.
- `rule meeting_room_hours > 24 * days_member`: no one can book more hours than the hours that exist between start and end.
- `rule membership_start == membership_start.min()`: the member started on the first day the records begin (2021-01-01). We cannot see before that day, so the tenure may be cut off ("left censored"). It is a limit of the data, not an error.

**What we saw.** Chart "Members affected by each rule" (cell 19, one picture). Counts, from largest to smallest:

| rule | members | share |
|---|---|---|
| lifetime_value == 0 (placeholder?) | 1,743 | 11.3% |
| days_since_last_visit == 999 (placeholder) | 1,298 | 8.4% |
| membership_start on the first day of the records | 597 | 3.9% |
| n_colleagues_on_account == -1 (placeholder) | 566 | 3.7% |
| last_badge_swipe after end/extract date | 240 | 1.6% |
| membership_end < membership_start | 152 | 1.0% |
| total_visits == 0 but avg_weekly_visits > 0 | 109 | 0.7% |
| age < 16 | 98 | 0.6% |
| plan_days_per_week not a real plan length | 97 | 0.6% |
| lifetime_value < 0 | 82 | 0.5% |
| n_renewals < 0 | 66 | 0.4% |
| days_since_last_visit < 0 | 56 | 0.4% |
| age > 100 | 45 | 0.3% |
| avg_weekly_visits > 7 | 42 | 0.3% |
| total_visits < 0 | 42 | 0.3% |
| meeting_room_hours > 24 x days of membership | 32 | 0.2% |
| meeting_room_hours < 0 | 16 | 0.1% |
| entitled_visits_last_period == 0 | 10 | 0.1% |
| event_space_hours < 0 | 8 | 0.1% |
| guest_passes_issued < 0 | 7 | 0.0% |

Total: 3,352 members (21.7%) break at least one rule. (The 20 rules sum to more than 3,352 because one member can break several.)

**How to read the chart.** Long bar = many members. The top two bars are placeholders, not typos. The chart counts rows of the raw file (15,465), before duplicates are removed, so later counts after de-duplication can be a little smaller (for example 82 negative lifetime values here, 81 in the final table).

**Why this decision.** A systematic scan beats "we noticed it": nothing is repaired unless a rule found it, and each rule's count is later compared with a "members still breaking the rule" count of 0 (Q4.10). Opposite choice: tighter or looser thresholds change counts (age below 18 instead of 16, for example), so the thresholds are stated as assumptions.

**Check that it worked.** The same masks are reused in cells 23 and 24, so repairs and checks use identical definitions.

**Picture idea.** The notebook already has the bar chart. Possible extra, an UpSet-style or heatmap picture of which rules co-occur: matplotlib heatmap of `pd.concat(rules.values(), axis=1).T @ ... ` i.e. the 20x20 co-occurrence matrix `M = R.T.dot(R)` where `R = pd.concat(rules, axis=1).astype(int)`. It would show that negative lifetime values and negative visits come from the same rows (see Open points, item 4).

---

## Q3.2 What are `tenure_days` and `snapshot_date`? (cell 19, first lines)

**Question.** "What is tenure, and why does the code use `fillna(snapshot_date)`?"

**Idea in plain words.** Tenure is how long a member has been with ACDC: end date minus start date. For members with no end date (still members), "end" is the extract date, `snapshot_date` (2024-01-01), because that is the last day the file knows about. So tenure is a count of days up to either the end or the extract.

**How.** `df["membership_end"].fillna(snapshot_date) - df["membership_start"]` subtracts two date columns and gives a time difference; `.dt.days` turns it into a whole number of days. `fillna(snapshot_date)` fills NaT (the former 1970 placeholders) with the extract date.

**What we saw.** `tenure_days` ranges from 2 to 1,095 days (cell 50 table), median 282.5, mean 374.91. 1,095 days = 2021-01-01 to 2024-01-01, so the maximum equals the whole 3-year window.

**Why this decision.** Tenure is the variable most tied to value (rank correlation 0.93, Q9.2). Alternative: use months. Days keep full detail.

**Check that it worked.** 152 members of the raw file have an end before their start; their tenure is set to NaN (Q4.3). In the final table the output of cell 50 says 297 members have no tenure (`tenure_days: 297`). That number does not reconcile with 152, and our own rerun shows why: after the duplicates are dropped, only 148 members truly have an end before their start, and cell 50 sets 149 more to NaN by mistake (a mask built before the rows were renumbered). See Open points, item 1. This is our own check, not a notebook output.

**Picture idea.** TikZ timeline: start date dot, end date dot (or "snapshot 2024-01-01" arrow for active), a bracket "tenure_days". Two rows: an ended member and an active member. A matplotlib histogram of `tenure_days` already exists in cell 52 (top middle panel, see Q10.6).

---

## Q3.3 What is `expected_recency` and why do we recompute it? (cell 19)

**Question.** "Why do we compare `days_since_last_visit` with a number built from dates?"

**Idea in plain words.** The file has a column `days_since_last_visit`, and it also has the date of the last swipe. If the column is honest, it should match "end (or extract) date minus last swipe date". `expected_recency` is that recomputation. If the two disagree for valid rows, the column cannot be trusted.

**How.** `(df["membership_end"].fillna(snapshot_date) - df["last_badge_swipe"]).dt.days`. Note it measures from the end date for ended members, and from the extract date for active members. (See Open points, item 2: the decision table says "extract date minus last swipe" for everyone.)

**What we saw.** See Q3.4: 98.0% match within 1 day.

**Why this decision.** Recomputation from dates gives us one definition of recency for everyone, and removes the placeholder 999.

**Check that it worked.** Q3.4.

**Picture idea.** Scatter plot (matplotlib) of reported `days_since_last_visit` (excluding 999) against `expected_recency`, computed as in the cell from `data/acdc_members.csv` after parsing dates. Points should sit on the diagonal; 999 rows are shown separately as a horizontal line at y = 999. TikZ alternative: a number line with start, last swipe, end, and the two distances labelled "reported" and "recomputed".

---

## Q3.4 Is 999 a real gap or a placeholder? (cell 21, Q1)

**Question.** "`days_since_last_visit` = 999 happens 1,298 times. Is it a real value or a code for unknown?"

**Idea in plain words.** A real gap of 999 days would match the dates: the last swipe would be about 999 days before the end or extract. If 999 is a placeholder, the dates will show an ordinary gap and the 999 tells us nothing.

**How.**
- `is_999 = df["days_since_last_visit"] == 999` (mask).
- `gap = (reported - expected_recency)[~is_999]`: for the non-999 rows, reported minus recomputed.
- `gap.abs().le(1).mean()`: `.abs()` removes the sign, `.le(1)` means "less than or equal to 1", `.mean()` of True/False is a share. So: the share of rows within 1 day of the recomputed value.
- For the 999 rows: the share whose `last_badge_swipe` lies between `membership_start` and `snapshot_date` (a plausible date inside the membership window).

**What we saw.**

| test | result |
|---|---|
| reported minus recomputed recency, share within 1 day (rows that are not 999) | 98.0% |
| 999 rows with a swipe date inside the membership window | 99.1% |

**What it means.** For normal rows, the reported column agrees with the dates 98% of the time, so the dates are a good yardstick. For the 999 rows, the dates look normal (99.1% are inside the window), so a real gap of 999 days is not what the dates say. Also, the whole file only spans 1,095 days, so 999 days would be a very unlikely value for 1,298 members. Hence 999 is a code for "unknown". (Some 999 could be genuine; we cannot tell, so the replacement does not need to.)

**Why this decision.** Replace the whole column by the recomputed `recency_days` (Q4.2). Alternatives: set the 999 to missing and keep the rest of the column (keeps the placeholder-free rows but leaves negatives and the two different meanings). Opposite choice: if recomputed and reported disagreed for valid rows (for example only 50% match), the dates would be the wrong side and we would keep the reported column.

**Check that it worked.** After the repair, `recency_days` is never negative and has no 999 (Q4.10).

**Picture idea.** Redraw as above (scatter reported vs recomputed, with the 999 band). Or a bar pair: "share within 1 day = 98.0%" vs "999 rows inside window = 99.1%".

---

## Q3.5 Is `lifetime_value == 0` real? (cell 21, Q2)

**Question.** "1,743 members have lifetime value 0. Are they free members, or is 0 a code for unknown?"

**Idea in plain words.** If zero means "pays nothing", these members should look different from the others (shorter stay, fewer visits, fewer renewals). If they look just like paying members, then 0 is not a real amount.

**How.** `zero = lifetime_value == 0`, `paid = lifetime_value > 0`. For each group the code takes the count, the median `total_visits`, the median `tenure_days` and the mean `n_renewals`. `df.loc[mask, col].median()` means "median of that column over the masked rows". Also `df.loc[paid, "lifetime_value"].nsmallest(3)` lists the three smallest positive values.

**What we saw.**

| | lifetime_value = 0 | lifetime_value > 0 |
|---|---|---|
| members | 1,743 | 12,600 |
| median total_visits | 24.0 | 33.0 |
| median tenure (days) | 280.0 | 255.0 |
| mean renewals | 1.0 | 1.0 |

Smallest positive lifetime_value: 12.0, 12.0, 12.0.

**What it means.** The zero members stay as long as, visit about as often and renew as often as paying members. A real free member would likely have a very short tenure. The smallest positive value is 12, so values near zero do exist as real amounts and 0 sits suspiciously alone below them.

**Why this decision.** Set 0 to missing (Q4.9). Why not keep 0: it would put 1,743 members into the lowest value group whatever they pay, a wrong signal for the value perspective. Why not impute now: a fill-in is a statistical guess that depends on the model, so it is a Deliverable 2 choice. The opposite choice would be right if ACDC told us the zero members are free trials or complimentary passes. The decision log in the notebook states this.

**Check that it worked.** After the repair, 0 members have `lifetime_value == 0` (Q4.10), and `lifetime_value` is 18.0% unknown (6.7% originally missing + the zeros, then fewer after de-duplication).

**Picture idea.** Redraw (matplotlib): side-by-side boxplots or overlapping histograms of `tenure_days` for the zero group versus the paid group (both from `data/acdc_members.csv` after parsing). Two nearly identical shapes make the argument. TikZ alternative: a two-column "looks like free member?" checklist with the four rows above and ticks showing "same as paying".

---

## Q3.6 Is a negative value just a flipped sign? (cell 21, the user's example)

**Question (quoted comment).** "Is a negative value just a flipped sign? Then |value| should look like the values of members with similar visits."

**Idea in plain words.** Suppose a data-entry accident put a minus in front of a number. Then the size of the negative number is the true value, and it should look like the numbers of ordinary members. If instead the negatives are small, or belong to unusual members, a flipped sign is not the best story. So we compare the size |value| of the negatives with the positives, and the visits of the negative members with the visits of the others.

**How.** For `lifetime_value` and `n_renewals`: `neg = df[col] < 0`. The print compares (1) `df.loc[neg, col].abs().median()` against the median of the positives, and (2) the median `total_visits` of the negative members against everyone else. `.abs()` is the absolute value (drops the sign). It also prints the tier mix of members with negative `lifetime_value`.

**What we saw.**

| variable | negatives | median of size (|negative|) | median of positives | median total_visits (negative group) | (others) |
|---|---|---|---|---|---|
| lifetime_value | 82 | 704 | 1,667 | 6 | 35 |
| n_renewals | 66 | 2 | 2 | 91 | 34 |

Tier of the negative lifetime_value members: hot_desk 0.41, flex 0.27, full_time 0.18, dedicated_desk 0.12, private_office 0.01.

**What it means.**
- `n_renewals`: the negatives have the same typical size (2) as the positives, so a flipped sign is possible. But their visits (91) are higher than normal (34), which is odd for a plain accident, so this is not proof.
- `lifetime_value`: the sizes are about half the typical positive value (704 vs 1,667) and the members visit far less (6 vs 35). Most are on cheap tiers (68% hot_desk or flex). A flipped sign would turn up members that look normal (35 visits, size near 1,667). They do not, so the notebook concludes "refunds or credits on short memberships", and keeps the values as they are.

**Honest caveat (Open points, items 4 and 5).** (a) The visits comparison in the notebook is against all other members, not against members matched on visits as the code comment suggests. (b) The "6 visits" is computed before the visits are repaired. In the raw file, 31 of these 82 members have negative `total_visits`, and 31 of the 42 members with negative visits have a negative lifetime value. So the median 6 is partly caused by broken visit values, and the refund story is less certain than the text says. This is our own check, not a notebook output.

**Why this decision.** `lifetime_value < 0`: keep, do not change (the notebook's reasoning above); `n_renewals < 0`: set to missing, because a count cannot be negative and we cannot confirm a sign flip. Opposite choices: if ACDC says credits are not revenue, drop or set to missing; if the negatives were sign errors, take the absolute value.

**Check that it worked.** `n_renewals < 0`: 0 after the repair. `lifetime_value < 0` is intentionally unchanged: 81 remain in the final table (stated in cell 53's markdown; not printed by a cell).

**Picture idea.** Redraw (matplotlib), using `data/acdc_members.csv` after converting `lifetime_value` to numbers: histogram of `abs(lifetime_value)` for the negatives (82 values) overlaid on the histogram of positive `lifetime_value` of hot_desk and flex members with at most 10 visits (a matched comparison). A second panel: scatter of `total_visits` against `lifetime_value` for the negative group. The existing hexbin in cell 44, left panel, shows a small cloud of points below zero at tenure 100-1,000 days: those are the negative values (axis limits cut at the 0.1% and 99% quantile).

---

## Q3.7 Does each tier have one plan length? (cell 21, Q3)

**Question.** "Why a cross-table of `plan_tier_clean` and `plan_days_per_week`?"

**Idea in plain words.** Each tier is sold with one number of days per week. So if a member has the wrong length (0 or 9 days), the tier is right and the length is the error, because the tier column agrees with everything else. A cross-table (rows = tier, columns = plan length, cells = number of members) shows that structure.

**How.** `pd.crosstab(df["plan_tier_clean"], df["plan_days_per_week"]).reindex(tier_order)` counts members for each (tier, length) pair; `.reindex(tier_order)` orders the rows from cheapest to most premium.

**What we saw.**

| tier | 0 | 2 | 3 | 5 | 7 | 9 |
|---|---|---|---|---|---|---|
| hot_desk | 14 | 5,186 | 0 | 0 | 0 | 15 |
| flex | 20 | 0 | 5,411 | 0 | 0 | 22 |
| dedicated_desk | 3 | 0 | 0 | 1,543 | 0 | 6 |
| full_time | 5 | 0 | 0 | 2,460 | 0 | 10 |
| private_office | 1 | 0 | 0 | 0 | 663 | 1 |

**What it means.** Every tier has exactly one real length: hot_desk 2, flex 3, dedicated_desk 5, full_time 5, private_office 7. Dedicated desk and full time share 5 days. The 0s and 9s (97 members) are off that pattern, so they are errors in the length field. A 0 or 9 appears in every tier, so a "tier mix-up" is not the story. (97 members is also the count of the rule `plan_days_per_week not a real plan length`.)

**Why this decision.** Restore the length from the tier (Q4.4). Opposite choice: if lengths varied inside a tier (for example some flex members had 2 or 4 days), this would not be a field error but a different plan, and restoring it would erase information. Caveat: this works only for rows where the tier itself is present; 105 tiers are missing.

**Check that it worked.** "plan_days_per_week not a real plan length: 0" after repair (Q4.10).

**Picture idea.** Redraw as a heatmap of the cross-table (matplotlib or seaborn `heatmap(annot=True, fmt="d")`, one-sided colours), from `data/acdc_members.csv` after cleaning labels. The strong diagonal blocks plus faint 0 and 9 columns make the point. TikZ alternative: five tier boxes each with an arrow to one number of days, and two grey "error" arrows (0 and 9).

---

## Q3.8 What do the smaller rules mean one by one? (cells 19 and 22)

**Question.** "I do not understand some of the rules in the chart. What is each one testing, and why is the action different for each?"

**Idea in plain words.** Each rule asks "can this value be true?". The answer has three kinds: a code or error we can repair, an error we cannot repair so we make it missing, or an odd value we cannot prove is wrong so we only flag it.

| rule | what it tests | action (from the decision table, cell 22) | why |
|---|---|---|---|
| `days_since_last_visit < 0` and `== 999` | recency must be 0 or more and 999 is a code | replace the column by recomputed `recency_days` | Q3.4 |
| `n_colleagues_on_account == -1` | a count cannot be -1 | 0 for individual accounts, missing for team accounts | every valid individual account has 0 colleagues and every valid team has at least 1 (the individual case is certain) |
| `lifetime_value == 0` | placeholder? | set to missing | Q3.5 |
| `lifetime_value < 0` | refund or error? | keep | Q3.6 |
| `n_renewals < 0` | a count cannot be negative | set to missing | Q3.6 |
| `total_visits < 0` | a count cannot be negative | recompute from the weekly average (see Q4.5) | note: this is not in the decision table |
| `total_visits == 0 but avg_weekly_visits > 0` | two columns contradict | same recomputation | |
| `avg_weekly_visits > 7` | more than a visit a day | flag, do not change | cannot tell which value is wrong; very active members could be real |
| `meeting_room_hours < 0`, `event_space_hours < 0`, `guest_passes_issued < 0` | amounts cannot be negative | set to missing | |
| `meeting_room_hours > 24 x days of membership` | more hours than exist | set to missing | |
| `age < 16`, `age > 100` | outside 16-100 | set to missing | errors form two groups (see below), no honest correction |
| `plan_days_per_week` not 2, 3, 5, 7 | impossible length | restore from tier | Q3.7 |
| `entitled_visits_last_period == 0` | a plan always entitles some visits | set to missing | also avoids dividing by zero in `utilization_ratio` |
| `membership_end < membership_start` | an interval cannot end before it starts | tenure set to missing; dates left as they are; flag `dates_inconsistent` | we cannot tell which date is wrong |
| `last_badge_swipe after end/extract date` | swipe after the member left | flag `dates_inconsistent` only | same |
| `membership_start on the first day of the records` | tenure may be cut off | flag `start_censored` | a limit of the data, not an error |

About ages: the notebook says the errors form two groups, 1 to 9 and 131 to 149. We checked the raw file: the low group has ages 1 to 9 (97 members) plus one member aged 14, and the high group 131 to 149 (45 members). So "1 to 9" is almost exact. Two clear islands far from real ages (16 to 93) suggest two different mistakes (for example a missing digit or an extra digit), so no single correction rule is honest.

**Check that it worked.** Q4.10.

**Picture idea.** TikZ decision tree: "Is the value possible?" -> no -> "Can another column tell us the right value?" -> yes: repair (plan length from tier, individual account colleagues = 0, recency from dates); no: set to missing; "Is it just odd?" -> flag (visits above 7 a week, dates out of order, start on first day). Counts from the chart at each leaf.
