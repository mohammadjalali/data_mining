# 16. Open points (things in the notebook that look wrong, unexplained or weakly supported)

Nothing was changed. Each point says where it is, what we saw, how sure we are, and what the group should decide. "Our own check" means we re-ran the notebook cells with extra code; the number is not in the saved outputs.

Priority guide: A = changes a printed number or a claim, B = weak evidence or loose wording, C = small wording or presentation.

---

## A. Numbers or claims that are off

### 1. (A) `tenure_days` is set to missing for 149 wrong members (cell 50)
- Cell 50 repeats the line `df.loc[rules["membership_end < membership_start"], "tenure_days"] = np.nan` ("kept as a visible reminder if run alone"). But `rules` was built on the 15,465 raw rows, and the table was renumbered by `reset_index(drop=True)` in cell 32 after 356 rows were dropped. Pandas aligns a True/False mask to the table by row label, so the mask now points at different members.
- Evidence: the notebook shows 297 members with missing `tenure_days` (cell 50), but only 148 members truly have an end before their start (our own check). 149 extra members lose their tenure for no reason. Also the median tenure of ended members is 248.5 in cell 47 and 248.0 in cell 52, which is the same bug showing in two outputs.
- Effect (our own check): overall median 283.0 instead of 282.5; H1 size 2,971 instead of 2,941; H4 size 4,499 instead of 4,452. The story does not change.
- Decision for the group: remove that line (the repair in cell 23 already did it correctly before the rows were renumbered), or build the mask again on the current table.

### 2. (A) `recency_days` is described differently from how it is computed (cells 22, 23, 19)
- The decision table says `recency_days` = "extract date minus last swipe". The code is `membership_end.fillna(snapshot_date) - last_badge_swipe`. For ended members this is the time between their last swipe and the day they left, not the time to the extract.
- Effects: the comparison "recency 10 days (ended) vs 19 days (active)" in cell 47 is not like for like; the recency part of the RFM score treats an ended member who left yesterday after a swipe a year ago as "recent" in a different sense; H3's "last swipe 4 days ago" is correct for active members only (H3 is active by rule). The 98.0% agreement in cell 21 was measured against this same definition, so it proves the reported column used the same definition, not that it is the best one for engagement.
- Decision for the group: either change the text to the real definition, or use `snapshot_date - last_badge_swipe` for everyone, and say why.

### 3. (A) `total_visits` repair is a ratio estimate and is missing from the decision table (cell 23)
- The text above the table says everything that needs "a median or a ratio" is left missing. The code replaces 151 `total_visits` (42 negative, 109 zero with positive average) by `avg_weekly_visits * days / 7`.
- The formula looks sound: in our own check, for normal members the ratio total_visits / formula is within 1% for the middle half and within 25% for 97%. For the 42 negative rows the absolute value does not match the formula (median ratio 0.27), so a sign flip is not the cause. None of this validation is shown in the notebook.
- Decision for the group: add a row to the decision table with the evidence, or leave these members missing like the others.

### 4. (A) Negative `lifetime_value` and negative `total_visits` belong to the same rows (cell 21, our own check)
- In the raw file, 31 of the 82 members with negative lifetime value also have negative `total_visits`, and 31 of the 42 members with negative visits have negative value. That suggests whole rows were damaged by one process.
- The notebook argument "refunds or credits on short memberships" uses the median visits (6 vs 35), which is computed before the visits are repaired. After the repair the median visits of the negative-value members is 27 (our own check). So the "far fewer visits" evidence mostly disappears, and the refund story is much weaker.
- Decision for the group: re-examine "keep negative lifetime value". Options: keep but flag, set to missing (like n_renewals), or take the absolute value if a sign flip can be shown. Ask ACDC whether credits exist.

### 5. (A/B) The sign-flip test is not matched on visits (cell 21)
- The code comment says "|value| should look like the values of members with similar visits". The code compares |negative| (median 704) with the median of ALL positive values (1,667), and the visits of the negative group with all others. It does not compare with members of similar visits.
- A matched comparison (our own check, positive value, hot_desk or flex, at most 10 visits, 3,538 members) gives a median value of 264, while the negatives have 722 (cleaned table). So |negative| is far from both references (1,667 and 264). The test is inconclusive, not clearly against a sign flip. Together with item 4, this argument should be redone.

### 6. (B) "16 repeated ids" is really 15 (cell 30, cell 32)
- The file has 15 repeated ids (the last 15 rows). The notebook prints "16 repeat the id of their original" because `CW015101` is also a copy of a member with a lower id; both of its rows are dropped and both fall in the "repeat the id" count. By cause: 15 repeated ids and 341 copies under another id (not 340). The total 356 is right. CLAUDE.md and the notes say 15.
- Decision for the group: write one sentence of explanation or change the wording to "15 repeated ids plus 341 copies under another id".

### 7. (B) Some "checks" are true by construction (cell 24)
- `recency_days < 0: 0` is guaranteed by `clip(lower=0)`; `lifetime_value == 0: 0` by the line that sets them to NaN; the same for several others. They test the code, not the data. Also `clip(lower=0)` silently gives recency 0 to the 240 members whose last swipe is after the end/extract date.
- Decision for the group: say so in a sentence, or add informative checks (for example, recency vs reported recency after repair).

### 8. (B) The hours limit is very loose (cells 19, 23, 38)
- The rule "more than 24 hours a day of membership" removes only 32 members. After cleaning, the largest `meeting_room_hours` is still 12,372. That member has 528 days of tenure, that is 23.4 hours of meeting room per day. The variable still has skew 38.2 and 22% outside the fences. It is probably still wrong data, and a meeting room is not booked all day, every day. The notebook's own reasoning for 41,220 ("nearly five years non-stop") would also reject 12,372 (1.4 years non-stop).
- Decision for the group: use a stricter physical limit (for example 8 to 12 hours a day) with a reason, or flag these as extreme.

### 9. (A/B) The extreme tail of `lifetime_value` was not inspected one by one (cells 38-40, 66)
- Cell 39 uses the median of the top 1% (32,816) to argue the top values are real. Our own check: 46 members have a value above 100,000 and 17 above 1,000,000; there is a gap (no member between 86,250 and 100,000). Their tiers: flex 18, full_time 10, private_office 6, dedicated_desk 5, hot_desk 5. A hot_desk or flex member with 1 million lifetime value is hard to believe when the tier medians are 353 and 1,853. It could be a unit error (cents, or a factor 100).
- Also in the top 1%: 26% flex and 12% hot_desk.
- Decision for the group: look at these 46 rows, and decide to flag, cap or analyse separately; the finding "keep the top members" is probably right for the 25,000 to 86,000 group, and doubtful for the 46.

### 10. (B) Some claims are stated but not shown by any output
- "Every valid individual account has 0 colleagues and every valid team at least 1" (Q4.6).
- "When the flag is False, the known hours are 0" (Q4.7).
- "81 negative lifetime values in the final table" appears only in markdown.
- "Ages: errors fall in 1 to 9 and 131 to 149": our check found one more value at 14 (98 values under 16 = 97 aged 1 to 9, plus one aged 14).
- Decision for the group: add one cross-table or print for each, because the guide says every decision needs evidence.

---

## B. Presentation and interpretation

### 11. (A) The histogram grid shows only 7 of the 14 metric variables (cell 37)
- `zip(axes[0], axes[1], metric_features)` stops after the 7 columns of the grid. Missing: meeting_room_hours, event_space_hours, guest_passes_issued, entitled_visits_last_period, actual_visits_last_period, n_renewals, lifetime_value. The text under the chart ("most visit, add-on and value variables are strongly right-skewed") is supported by the skew table, not by the picture. Fix: use `plt.subplots(2, 14)` or two figures.

### 12. (B) The 63% in cell 38 mixes outliers and missing values
- The mask `~df[c].isna() & ~(outside fences)` drops any member with any missing metric. In our rerun 25.7% of members have at least one missing metric value, and 51.1% are outside a fence on some variable when missing values are ignored. The message (the rule cannot be default) survives with 51%, but "63% are outliers" is not exact. For variables whose Q1 and Q3 are both 0, the fences are at 0, so every user counts as an outlier.

### 13. (B) The curse-of-dimensionality table mixes dimension and variable choice (cell 61)
- "n variables" means the first n columns in list order, so each step also changes which variables are used (age and n_colleagues first). The pattern may be driven by the variables, not only by their number, and values are rounded to 1 decimal. A cleaner test: add pure noise columns to the first two real variables.

### 14. (B) The PCA map seems to show several dense blobs (cell 64)
- The text says flagged members lie on the edges, "not as one separate island". Our reading of the picture is that the grey cloud itself has at least three or four dense blobs. This could be real structure (tiers?) and a useful hint for D2. Worth one sentence and one coloured version (by tier).

### 15. (B) Hypothesis tables partly restate the rules (cell 68)
- H2 is active by rule, so "100% active", "median utilization 0.0" and for H4 "0% active" say nothing new. The informative cells are those the rule does not fix (value, tenure, recency). Say so, or the examiner may call the evidence circular.

### 16. (C) Two features in section 9 have patterns that are not explained
- `rfm_score` has two clear humps (cell 52, bottom middle), at about 0.3 and 0.6. Probably the two value bands that also show in the hexbin (about 300 and 5,000 to 10,000). Not stated in the text.
- The tenure histogram has a tall spike at 1,095 days for active members (members present since the first record day; the `start_censored` flag), also not stated.

### 17. (C) The distance-share figure
- The notebook prints 88%. If you remember 89%, that is a slip, or an earlier run; the saved output says 88%. Check before saying a number in the oral.

### 18. (C) Small wording slips
- Cell 69 text says H3 value 637 while the table says 638.0.
- Cell 53 says "81 members (82 in section 4)", correct, but only the second number is in an output.

### 19. (A for the course rules) Text flagged as AI draft
- Cells 53, 56, 66 and 69 say "first reading, for the group to rewrite" or "first draft". The project rules require the interpretive text and recommendations to be the group's own, and AI use to be disclosed. Before hand-in the group must rewrite these paragraphs in its own words and list the AI help in the AI usage statement.
