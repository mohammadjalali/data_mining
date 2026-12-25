# 01. Business understanding, loading the file, first look (notebook sections 1 and 2, cells 0-7)

How to read these notes: every entry has the same parts. Question, idea, how, what we saw, why this decision, check, picture idea. All numbers are copied from the saved outputs of `notebooks/Group37_EDA_Code.ipynb`. If a number is not in an output, the note says so.

---

## Q1.1 What are we even trying to do? (section 1, cell 2)

**Question.** "Why do we clean and explore at all? What is the business goal?"

**Idea in plain words.** ACDC rents desks and offices. It wants to know which kinds of members it has, so it can decide whom to market to, how to price, and whom to try to keep. We will group members (clustering) from three views:
- **Value**: what a member is worth (`lifetime_value`, tier, renewals).
- **Behaviour**: how the space is used (visits, utilization, add-ons).
- **Lifecycle**: where the member is in their time with ACDC (tenure, active or ended, recency).

This notebook (Deliverable 1) does not cluster. It asks two things: is the data fit for clustering, and what does it already tell us?

**How.** Nothing is computed. The table in cell 0 maps each question to the sections that answer it (for example "Will distances behave?" is section 11).

**What we saw.** Not applicable (text only).

**Why this decision.** The guide (section 2) asks for several perspectives that are merged at the end. Fixing the three views early tells us later which variables belong to which view.

**Check that it worked.** Not applicable.

**Picture idea.** TikZ diagram: three overlapping circles (Value, Behaviour, Lifecycle) with example variables in each circle and "final segmentation" in the middle where the three are merged. No data needed.

---

## Q1.2 Why do we keep an untouched copy `df_original`? (section 2, cells 3-4)

**Question.** "The notebook does `df_original = df.copy()` right after loading. Why? And why `sep=';'`?"

**Idea in plain words.** Every later sentence of the form "this fix changed N values" needs something to compare with. If we overwrite the table, the evidence is gone. The copy is our "before" photo.

**How.**
- `pd.read_csv("../data/acdc_members.csv", sep=";")` reads the file. The file uses semicolons, not commas, between columns, so we must say so, otherwise everything lands in one column.
- `df.copy()` makes an independent copy. Without `.copy()`, both names would point to the same table and changing `df` would also change `df_original`.
- `sns.set_theme(style="white", ... axes.grid False, spines False)` only sets chart style (white background, no grid, no frame). It is the project's chart rule, not an analysis.
- `pd.set_option("display.max_columns", 100)` only lets pandas print all 31 columns.

**What we saw.**

| item | value |
|---|---|
| shape | (15465, 31) |
| first member | CW000001, age 38.0, Female, IT, Portugal, plan_tier `flex`, plan_days_per_week 3 |

`df.head(3)` also shows messy things already: country `DE` for member 3, plan_tier `HOT_DESK` for member 2, `membership_end` 1970-01-01 for members 2 and 3, and `days_since_last_visit` -17 for member 1.

**Why this decision.** Alternative: re-read the CSV whenever we need the original. That also works, but a copy in memory is faster and cannot be changed by mistake. It is used later in the before/after chart (cell 26) and the duplicate check (cell 30).

**Check that it worked.** The 15,465 rows in the shape are the baseline that the final line "15,465 -> 15,109" is measured against.

**Picture idea.** TikZ: a table icon with an arrow going to two boxes, "df_original (frozen)" and "df (we repair this)", then dashed arrow from both into "before vs after counts". No data.

---

## Q1.3 What does `df.info()` tell us before any chart? (cell 5)

**Question.** "What are the non-null counts and the dtypes for?"

**Idea in plain words.** `info()` shows, for each column, how many values are present and which type pandas guessed. A type that does not fit the meaning is a warning sign: a date stored as text cannot be subtracted, a number stored as text cannot be averaged.

**How.** `df.info()` prints one line per column. "Non-Null Count" is the number of cells that are not NaN (NaN = "not a number", pandas' marker for a missing value). `str` is how pandas 3 labels text columns.

**What we saw** (selected rows from the output).

| column | non-null of 15,465 | dtype | what it means |
|---|---|---|---|
| age | 14,907 | float64 | 558 missing |
| gender | 14,935 | str | 530 missing |
| country | 15,035 | str | 430 missing |
| plan_tier | 15,360 | str | 105 missing |
| membership_start / membership_end / last_badge_swipe | 15,465 | str | dates stored as text |
| meeting_room_hours | 14,167 | float64 | 1,298 missing |
| guest_passes_issued | 14,194 | float64 | 1,271 missing |
| lifetime_value | 14,425 | str | 1,040 missing AND stored as text |
| uses_print | 15,465 | int64 | other flags are bool |

Overall: 9 bool, 6 float64, 7 int64, 9 str columns.

**Why this decision.** Nothing is changed here. It only produces suspicions that sections 3 and 4 test with checks.

**Check that it worked.** Not applicable. The suspicions are confirmed in Q2.2 (missing counts) and Q2.3 (text shapes).

**Picture idea.** Redraw as a small matplotlib bar chart from `data/acdc_members.csv`: `df.isna().mean().mul(100)` per column, horizontal bars, only columns above 0. It shows the same seven gaps as cell 9 at a glance. A second TikZ idea: a column strip coloured by dtype (blue numbers, orange text, green bool) with the three date columns and `lifetime_value` marked "wrong type".

---

## Q1.4 What do the minimum and maximum in `describe()` reveal? (cells 6-7)

**Question.** "The notebook says 'already visible in describe and info, before any chart'. What exactly is visible?"

**Idea in plain words.** For a count or an amount, a negative minimum or a huge maximum cannot be real. `describe()` gives count, mean, std, min, quartiles and max per column, so impossible values jump out.

**How.** `df.describe().T.round(1)` summarises numeric columns; `.T` turns the table sideways so each variable is a row. The second call, `select_dtypes(include=["object","string"]).describe().T`, summarises text columns: count, number of unique values, the most frequent value (`top`) and how often it appears (`freq`).

**What we saw.**

| variable | min | median | mean | max | why it is suspicious |
|---|---|---|---|---|---|
| age | 1.0 | 34.0 | 34.9 | 149.0 | a 1-year-old, a 149-year-old |
| n_colleagues_on_account | -1.0 | 0.0 | 0.5 | 9.0 | -1 is not a count |
| plan_days_per_week | 0.0 | 3.0 | 3.4 | 9.0 | 0 and 9 days per week |
| days_since_last_visit | -956.0 | 13.0 | 117.1 | 1212.0 | negative days |
| total_visits | -112.0 | 34 (50% = 34.0) | 110.4 | 6530.0 | negative visits |
| meeting_room_hours | -56.6 | 0.0 | 33.1 | 41220.0 | median 0 but mean 33, one value above 41,000 |
| event_space_hours | -13.5 | 0.0 | 5.1 | 602.8 | negative hours |
| guest_passes_issued | -24.0 | 0.0 | 6.2 | 589.0 | negative passes |
| n_renewals | -3.0 | 0.0 | 1.0 | 6.0 | negative renewals |

Text columns: `member_id` has 15,465 values but only 15,450 unique (top `CW015101`, freq 2). `lifetime_value` top value is `0` with freq 1,725 (as text). `membership_end` top is `1970-01-01` with freq 3,956. `gender` has 12 unique labels, `plan_tier` 19, `country` 33, `industry` 43.

Careful: `total_visits` 25%/50%/75% are 8 / 34 / 132 in the table (the table prints "34.0" for the median column). The mean of 110.4 is more than three times the median: right skew.

**Why this decision.** The notebook writes each suspicion into the markdown of cell 7, then tests it with a rule in section 4. "Odd" is not yet "wrong". Example: 41,220 meeting room hours is judged wrong only because 41,220 / 24 = 1,718 days, which is nearly five years of non-stop booking, longer than the 3-year file. That reasoning is tested for every member in Q3.1 (rule `meeting_room_hours > 24 x days of membership`).

**Check that it worked.** Not applicable here. The follow-up checks are in sections 3 and 4.

**Picture idea.** Redraw with matplotlib: a "min and max" dumbbell chart. For each of the nine variables above, draw a horizontal line from min to max with a dot at the median, plus a vertical band marking the "possible range" (age 16-100, counts at least 0, days per week 2-7). Computation: `df[cols].agg(['min','median','max'])` from `data/acdc_members.csv`. Use symlog for `meeting_room_hours` and `days_since_last_visit` because their ranges are huge.

---

### Notes for the reader on cell 7's side remark
`uses_print` is stored 0/1 while other flags are True/False. That is a harmless inconsistency, repaired in Q2.7 with `.astype(bool)`.
