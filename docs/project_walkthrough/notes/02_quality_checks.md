# 02. The four quality checks plus a placeholder scan (notebook section 3, cells 8-17)

Section 3 turns the suspicions of section 2 into checks and applies the first, mechanical repairs: labels, number and date formats, and the 1970 placeholder. Rules for impossible values come in file 03.

---

## Q2.1 Why "four checks plus a placeholder scan"? (cell 8)

**Question.** "What are the four checks and why is there a fifth?"

**Idea in plain words.** Bad values come from four places: (1) unusual but correct cases, (2) wrong measurements, (3) collection errors, (4) no code for "missing", so someone typed 999 or 0 instead. The standard checks are missing values, wrong types, strange category labels and duplicates. The placeholder scan covers the fourth cause, which the standard checks miss because a placeholder looks like a normal number.

**How.** No code in this cell. The duplicate check is placed at the end of section 4 on purpose: copies of one member only look alike after labels and values have been cleaned (see Q5.3).

**What we saw.** Not applicable.

**Why this decision.** A fixed order avoids doing a repair before the evidence for it is available.

**Check that it worked.** Not applicable.

**Picture idea.** TikZ flow: raw file -> [missing] -> [types] -> [labels] -> [placeholders and impossible values] -> [duplicates] -> cleaned table. Under each box, the count it finds (use the numbers in this file and file 03/05).

---

## Q2.2 Are there missing values, even hidden ones? (cell 9, "Check 1")

**Question.** "Blank strings can hide NaNs, so look for them first. What does that mean?"

**Idea in plain words.** A missing value can be stored as an empty cell (pandas reads it as NaN), or as a text like `" "`. The second kind is not counted by `isna()`. So we first count text cells that are empty after trimming spaces.

**How.**
- `df.select_dtypes(include=["object","string"])` keeps only text columns.
- `.apply(lambda s: s.str.strip().eq(""))` runs on each column: `str.strip()` removes spaces at both ends, `.eq("")` is True where what is left is empty.
- `.sum()` counts True per column; the second `.sum()` adds the columns.
- `df.isna().sum()` counts true NaN per column. `missing[missing > 0]` keeps columns that have any. `.assign(percent=...)` adds the percentage of 15,465 rows, rounded to 1 decimal.

**What we saw.** Blank strings hiding a missing value: 0.

| column | missing | percent |
|---|---|---|
| age | 558 | 3.6 |
| gender | 530 | 3.4 |
| country | 430 | 2.8 |
| plan_tier | 105 | 0.7 |
| meeting_room_hours | 1298 | 8.4 |
| guest_passes_issued | 1271 | 8.2 |
| lifetime_value | 1040 | 6.7 |

**Why this decision.** No action yet. We first need to know that no gap is hiding as text, so the counts above are the full truth. The 0 means the only missing values are real NaN. (An opposite result, for example 200 blanks, would have meant converting them to NaN before counting.)

**Check that it worked.** The counts match `df.info()` in Q1.3 (for example 15,465 - 14,907 = 558 for age).

**Picture idea.** Existing chart: none for this cell (a table). Redraw: horizontal bar chart of the percent column (matplotlib, `df.isna().mean()*100`, sorted). After section 4 the picture changes (cell 28 left panel, see Q4.12), so draw "before" and "after" bars side by side to show that the repairs add gaps on purpose (`lifetime_value` goes from 6.7% to 18.0%).

---

## Q2.3 Which text columns are really numbers or dates? (cell 10, "Check 2")

**Question.** "How do we find wrong data types? What is that `.str.replace(r"\d", "9")` doing?"

**Idea in plain words.** Instead of reading 15,000 values by eye, we reduce each value to its "shape": every digit becomes `9`, every run of letters becomes `a`. Then `1,234.50`, `€1,234.50` and `99.00` all show as a handful of shapes, and we count the shapes.

**How.**
- `df[c].dropna().astype(str)` makes the column text and removes NaN.
- `.str.replace(r"\d", "9", regex=True)` replaces each digit by 9. `\d` means "a digit".
- `.str.replace(r"[A-Za-z]+", "a", regex=True)` replaces each run of letters by `a`.
- `.value_counts().head(3).to_dict()` counts each shape and keeps the three most common.

**What we saw.**

| column | most common shapes (count) |
|---|---|
| lifetime_value | `9999.99` 4,550; `999.99` 4,418; `9` 1,725 |
| membership_start | `9999-99-99` 14,826; `99/99/9999` 639 |
| membership_end | `9999-99-99` 15,002; `99/99/9999` 463 |
| last_badge_swipe | `9999-99-99` 14,826; `99/99/9999` 639 |

`uses_print` values are `[0, 1]`, another flag `[False, True]`.

**What it means.** `lifetime_value` is stored as text, and the shape `9` (no decimals) is 1,725 rows: the single digit is the value `0` (cell 6 shows top value `0`, freq 1,725). Dates come in two formats: year-first with dashes and day-first with slashes. Only the top 3 shapes are printed, so euro signs and commas (rarer shapes) are not visible here; they are counted in Q2.6.

**Why this decision.** Detect with a systematic scan, then repair in Q2.6 and Q2.7. A date in two formats cannot be parsed by one rule safely (see Q2.7).

**Check that it worked.** After parsing, 0 dates are unparsed (Q2.7).

**Picture idea.** TikZ: a few real-looking values (`2021-08-01`, `03/06/2022`, `€1,234.50`) with arrows turning into the shapes `9999-99-99`, `99/99/9999`, `a9,999.99`. A matplotlib bar chart of the shape counts also works: `value_counts` per column from `data/acdc_members.csv`.

---

## Q2.4 Do category columns contain several spellings of one thing? (cell 11, "Check 3")

**Question.** "Why list every label?"

**Idea in plain words.** A category with 12 spellings of 3 genders would become 12 groups in a one-hot encoding (each label gets its own 0/1 column), and tiny groups with a variant spelling would silently be treated as different people.

**How.** `df[col].value_counts(dropna=False)` counts each distinct label; `dropna=False` also counts NaN. `.to_dict()` prints it as a dictionary; `.nunique()` counts distinct labels.

**What we saw.**

| column | labels | examples of variants (count) |
|---|---|---|
| gender | 12 (+ NaN 530) | `Female` 7,414, `female` 169, `F` 143, ` Female` 141 (leading space), `Male` 6,172, `M` 138, `Other` 465, `O` 8 |
| plan_tier | 19 (+ NaN 105) | `flex` 5,182, `Flex` 138, `FLEX` 133; `hot_desk` 4,974, `Hot Desk` 80, `hotdesk` 79 |
| country | 33 (+ NaN 430) | `Portugal` 9,959, `portugal ` 155, `Portucal` 142, `PT` 130, `portugal` 122 |
| industry | 43 | `Information Technology` 3,322, `IT` 53, `Tech` 40, `INFORMATION TECHNOLOGY` 54 |

**Why this decision.** We list rather than guess: the full list is how we found typos like `Portucal` and `Espana`. Merging is decided in Q2.5.

**Check that it worked.** After Q2.5, labels drop to 3, 5, 8 and 11.

**Picture idea.** Redraw: a "before and after" pair of bar charts for `country`, left = raw 33 labels as a long sorted bar chart (`df_original['country'].value_counts()`), right = 8 clean labels. The long tail of one-offs on the left shows why this matters. A TikZ alternative: a funnel with Portugal, PT, portugal, Portucal flowing into one box.

---

## Q2.5 Decision 1: how do we merge the variants? (cell 12-13)

**Question.** "Why a mapping and not dropping the odd rows? What does `norm()` do? What are `tier_map` and `canon`?"

**Idea in plain words.** Each leftover spelling is a code, typo or synonym of exactly one big category. So the right action is to translate it, not to delete the member. Two steps: (1) mechanically ignore case, spaces and punctuation; (2) by hand, map the few real synonyms (`PT`, `Holland`, `IT`).

**How.**
- `tier_order = [hot_desk, flex, dedicated_desk, full_time, private_office]` is the order from the data dictionary (cheapest to most premium).
- `norm(s)` = `s.str.lower().str.replace(r"[^a-z0-9]", "", regex=True)`. It lowercases and deletes every character that is not a letter or digit. `Hot Desk`, `HOT_DESK`, `hotdesk` all become `hotdesk`. `[^a-z0-9]` means "anything but a-z or 0-9".
- `gender_map`: strip spaces, lowercase, then `.map(dict)`. `.map` looks each value up in the dictionary. A value that is not a key becomes NaN. NaN stays NaN.
- `tier_map` is built with a dictionary comprehension so each tier accepts three spellings: `hot_desk`, `hotdesk`, `hot desk`.
- For `country` and `industry`: `synonyms[col]` holds the hand-made codes (`pt`, `uk`, `gb`, `de`, `deutschland`, `holland`, `it`, `tech`, ...). For everything else, `canon` is built with `groupby(norm(s))` and keeps the most common original spelling of each normalised label (`value_counts().index[0]`). So `portugal ` and `PORTUGAL` become the most common spelling, `Portugal`. `k.map(synonyms).fillna(k.map(canon))` means "use the hand mapping if there is one, otherwise the most common spelling".

**What we saw.**

| column | labels before | categories after | labels left untranslated |
|---|---|---|---|
| gender | 12 | 3 | 0 |
| plan_tier | 19 | 5 | 0 |
| country | 33 | 8 | 0 |
| industry | 43 | 11 | 0 |

The last column counts members whose raw label was present but whose clean label is NaN: `(df[c].notna() & df[f"{c}_clean"].isna()).sum()`. It would be non-zero if a variant were missing from a map.

**Why this decision.** Alternatives: drop rows with variants (loses thousands of members for no reason), or keep variants (a tier-based group silently loses members). Opposite choice would be justified if a variant carried meaning (for example `Other (Europe)` is kept as its own category on purpose). Missing gender and country become `Unknown` later (cell 23, Q4.8), because "unknown" is itself a group we can describe. Missing `plan_tier_clean` stays missing (0.7%).

**Check that it worked.** The "0 labels left untranslated" column is the check, as the notebook text says.

**Picture idea.** Redraw (matplotlib): small multiples of `plan_tier` showing raw 19 bars vs 5 clean bars, from `data/acdc_members.csv` using the same maps. Or TikZ: three arrows from `Flex`, `FLEX`, `flex` into `flex`.

---

## Q2.6 Decision 2a: how do we turn `lifetime_value` text into a number? (cell 14-15)

**Question.** "Why strip the euro sign and the comma?"

**Idea in plain words.** Text like `€1,234.50` cannot be added or averaged. We delete the euro sign, the comma and spaces and ask pandas to read the rest as a number.

**How.**
- `s.str.contains("€")` and `s.str.contains(",")` count entries with each mark.
- `df["lifetime_value"].str.replace("[€,\\s]", "", regex=True)` deletes any of euro sign, comma, whitespace.
- `pd.to_numeric(..., errors="coerce")` converts to numbers; text that cannot be parsed becomes NaN instead of raising an error. We then check that nothing was lost this way.

**What we saw.** With euro sign: 291. With thousands comma: 110. Converted: 14,425 of 14,425 non-missing values.

**Why this decision.** The count equals the number of non-missing text entries, so `errors="coerce"` swallowed nothing. If it had converted fewer, the leftovers would have been a new kind of garbage to inspect.

**Check that it worked.** 14,425 of 14,425.

**Picture idea.** TikZ: three example strings `4477.97`, `€4,477.97`, `4,477.97` -> `4477.97` with the numbers 291 and 110 printed beside the euro and comma branches. Or matplotlib: a stacked bar of the 14,425 split into plain, euro, comma (291 + 110 + the rest).

---

## Q2.7 Decision 2b: why do we parse dates with two explicit formats? (cell 15)

**Question.** "Why not just `pd.to_datetime(format="mixed", dayfirst=True)`?"

**Idea in plain words.** The file mixes `2021-08-01` (year-month-day) and `03/06/2022` (day/month/year). In pandas 3, the shortcut `format="mixed", dayfirst=True` also reads the ISO dates day-first, so 2021-08-01 becomes 2021-01-08 (1 August turned into 8 January). The error would silently change tenure and recency. So we decide the format per value.

**How.**
- `s.str.match(r"^\d{4}-\d{2}-\d{2}$")` is True when the whole text is four digits, dash, two digits, dash, two digits (`^` start, `$` end, `\d{4}` exactly four digits). That marks ISO dates.
- `out = pd.Series(pd.NaT, ...)`: NaT ("not a time") is the missing value for dates, the date counterpart of NaN.
- `out[is_iso] = pd.to_datetime(s[is_iso], format="%Y-%m-%d")` and `out[~is_iso] = pd.to_datetime(s[~is_iso], format="%d/%m/%Y")`. `~` flips True/False. Explicit formats leave no room for guessing.
- `naive` runs the shortcut on purpose. `(naive[c] != parsed).sum()` counts how many dates the shortcut gets wrong.
- `df["uses_print"].astype(bool)` turns 0/1 into False/True like the sibling flags.

**What we saw.**

| column | dates the shortcut misreads | unparsed by explicit parser |
|---|---|---|
| membership_start | 5,252 | 0 |
| membership_end | 3,940 | 0 |
| last_badge_swipe | 4,607 | 0 |

**Why this decision.** Evidence: the comparison of both parsers. Thousands of dates differ, so the shortcut is unsafe on this pandas version. The opposite choice would be justified on pandas 2, where the mixed parser did not flip ISO dates. Not every date flips (the day and month are equal for 1 January, or the day is above 12 so it cannot be a month), so the count is smaller than the number of ISO dates.

**Check that it worked.** "explicit parser leaves 0 unparsed" for all three columns.

**Picture idea.** TikZ calendar: `2021-08-01` going through "mixed + dayfirst" to `2021-01-08` (wrong, red) and through the explicit parser to `2021-08-01` (green). Also a matplotlib bar of the three misread counts (5,252 / 3,940 / 4,607) from the table.

---

## Q2.8 Decision 3: what does `1970-01-01` mean, and what are `snapshot_date` and `is_active`? (cells 16-17)

**Question.** "Why is the end date 1970-01-01 a placeholder and not a real date? What is `is_active`?"

**Idea in plain words.** 1970-01-01 is the "zero" of computer time (Unix epoch). A coworking space did not exist then. It appears in 3,956 rows, which is far too common to be real. If we used it as a date, tenure would be about minus 50 years. It most likely means "no end date yet", so those members are still members. We test that guess with the swipe dates: if it means "still here", their last swipe should be close to the extract date, unlike members with a real end date.

**How.**
- `snapshot_date = df["membership_end"].max()`: the latest end date in the file is taken as the date of the extract ("today" of the data). The 1970 placeholder can never be the maximum because it is the earliest possible date. Result: 2024-01-01. (The recent commit "simplify snapshot_date" is this line.)
- `df["is_active"] = df["membership_end"].dt.year == 1970`: True when the end date is the placeholder. `.dt.year` takes the year part of a date column.
- `df.loc[df["is_active"], "membership_end"] = pd.NaT`: replace the placeholder by a proper missing date. `.loc[rows, column] = value` writes into the selected rows of that column.
- `days_to_extract = (snapshot_date - df["last_badge_swipe"]).dt.days`: days from the last swipe to the extract.
- `groupby(is_active).agg(median=..., share_within_90_days=lambda x: x.between(0, 90).mean())`: for each group, the median days and the share of members whose last swipe is within 90 days. `.between(0,90)` gives True/False, and `.mean()` of True/False is the share.

**What we saw.** Extract date 2024-01-01. Members with the placeholder: 3,956 (25.6%).

| is_active | median days since last swipe | share within 90 days |
|---|---|---|
| False (has a real end date) | 351.0 | 0.15 |
| True (placeholder end date) | 19.0 | 0.61 |

**What it means.** Members with the placeholder swiped a median of 19 days before the extract, and 61% within 90 days. Members with a real end date swiped a median of 351 days before the extract (they left long ago), only 15% within 90 days. So the placeholder behaves like "still here", as guessed. The name `is_active` means "has no end date", not "is engaged" (see Q9.6: 847 of 3,875 of them have not swiped for 180+ days).

**Why this decision.** Alternatives: keep 1970 (wrong tenure of minus 50 years and wrecked distances), delete those rows (we would lose a quarter of the members, the current ones), or guess an end date (unsupported). A flag keeps the information. Opposite choice: if the swipes of the "no end date" members were as old as those of ended members, the placeholder would mean "unknown", not "active".

**Check that it worked.** The table above. Also `rules["membership_end < membership_start"]` can only work correctly because the 1970 values are now NaT (Q3.1).

**Picture idea.** Redraw (matplotlib) a timeline strip: x-axis time 2021-2024, 60 random members as horizontal lines from start to end (or to the snapshot line for active), coloured by active. Draw a vertical line at 2024-01-01 labelled "snapshot_date". Or a density plot of `days_to_extract` split by `is_active` (computed as in the cell) showing the active curve piled near 0-90 days and the ended curve spread to 1,000. TikZ alternative: number line with 1970 on the far left (greyed out, "placeholder = no end date") and 2021-2024 on the right.
