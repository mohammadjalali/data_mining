# 05. Duplicates: repeated ids and the same member under another id (notebook section 4, cells 30-32)

Why duplicates matter: a copied member counts twice in every mean and every cluster. Copies of one member sit close together, so a distance-based method may build a tiny cluster from them.

Short answer first: 15,465 rows become 15,109. We drop 356 rows: 16 that repeat an id, plus 340 that carry another id. (The number "16" needs a footnote, see Q5.6.)

---

## Q5.1 Is a repeated `member_id` an error? (cell 30, first block)

**Question (comment).** "Check 4: duplicates. `member_id` is the entity key, so first test a repeated key."

**Idea in plain words.** `member_id` is like a student number. Two rows with the same number should be the same person. But a repeated number is not automatically an error: it could be a legitimate second record (a renewal, a re-join, a plan change) with different values. We therefore ask whether the rows that share an id are identical in every other column.

**How.**
- `df["member_id"].duplicated(keep=False)`: `duplicated` is True for a row that has already appeared. With `keep=False` it marks ALL rows of a repeated group, including the first, so we count every row involved. (`keep="first"` would mark only the later copies; `keep="last"` only the earlier ones.)
- `df.duplicated(keep=False)` does the same but for the whole row (all columns equal).
- `df.index[df["member_id"].duplicated()].min()` and `.max()`: `duplicated()` with the default keep="first" marks the later copies; the code prints the first and last position (row number) of those.

**What we saw.**

| test | result |
|---|---|
| rows sharing a member_id | 30 |
| rows identical in every column | 30 |
| positions of the repeated rows (first, last, of 15,465) | 15,450 to 15,464 |
| rows sharing a member_id that are NOT identical copies | 0 |

Our own check on the raw file: 15 ids repeat once each (15 pairs), all 15 later copies at rows 15,450 to 15,464, the last 15 rows of the file.

**What it means.** Every repeated id is an exact copy, and all copies sit at the very end of the file. That looks like a batch appended twice by the export. If values had differed, we would have kept both rows and investigated.

**Why this decision.** Evidence: identical in all columns plus position at the end. Opposite choice: different dates or visit counts between rows with the same id would mean a real second record (renewal, re-join).

**Check that it worked.** After the drop: `member_id.is_unique` is asserted (Q5.6).

**Picture idea.** Redraw (matplotlib): a strip plot of the 15,465 row positions on the x-axis (thin vertical lines), with the 15 repeated rows in red and a zoom inset on the last 100 rows showing them in a block at the end. Computation: `np.where(df.member_id.duplicated())[0]` on `data/acdc_members.csv`. TikZ alternative: a long bar (the file) with the last small slice labelled "same 15 rows again".

---

## Q5.2 Can the same member appear under two different ids? (cell 30, second block)

**Question (comment).** "Then the same member under another id. Done here, after the cleaning, because the copies carry other spellings and other bad values than their originals."

**Idea in plain words.** Instead of comparing ids, ignore the id and compare everything else. If two members match in all other columns (same dates, age, exact lifetime value, same visits), a coincidence is not credible. But a copy may not look identical in the raw file: it can have `Flex` where the original has `flex`, or a bad value that we have since cleaned. So we compare after the cleaning, using the clean labels and repaired values.

**How.**
- `raw_labels = [gender, plan_tier, country, industry]`. These are replaced by their `_clean` versions, so we exclude the raw ones.
- `other_cols = [every column except raw_labels and member_id]`: 36 columns, including the derived ones (`recency_days`, `tenure_days`, flags).
- `id_num = df["member_id"].str[2:].astype(int)`: `str[2:]` drops the first two letters ("CW000123" -> "000123"), `astype(int)` makes 123.
- `twin = df.duplicated(subset=other_cols, keep=False)`: True for every row that has an identical partner in these 36 columns.
- `group = df[twin].groupby(other_cols, dropna=False).ngroup()`: gives each set of identical rows a group number. `ngroup()` numbers the groups; `dropna=False` keeps rows with NaN in the key (otherwise they would be ignored, and NaN would never match).

**What we saw.** Rows identical to another row in all 36 other columns: 701, in 345 groups (group sizes: 335 pairs, 9 triples, 1 group of 4). So 701 - 345 = 356 extra copies, matching the later number.

**Why this decision.** Evidence: a match in dates, age, visit counts and the exact lifetime value is not credible as a coincidence. Counter-case: two people on a team account with the same plan could match in a few columns, but not in all 36 including exact amounts. Opposite choice: if ACDC says that a re-joining member gets a new id with an identical history, these are one person with two records.

**Check that it worked.** Q5.3 to Q5.5 test the interpretation.

**Picture idea.** TikZ: two rows of a table side by side with ids `CW000123` and `CW015234`, every other column identical (green ticks) except the id (red), with the caption "same person, new id". Data-based: bar chart of group sizes (335, 9, 1).

---

## Q5.3 Would the same test have worked on the raw file? (cell 30, third block)

**Question (comment).** "Would the same test have found them before the cleaning? Count the groups whose raw rows were not identical."

**Idea in plain words.** We want to justify why this check is placed after the cleaning. So for each group we look at the raw text of the original columns. If the raw rows in a group are not identical (another spelling, another bad value), a raw comparison would have missed that group.

**How.** `df_original.loc[group.index, raw_cols].astype(str).groupby(group).nunique().gt(1).any(axis=1)`.
- `df_original.loc[group.index, raw_cols]`: the raw rows of the twin members, all raw columns except the id.
- `.astype(str)`: compare as text.
- `.groupby(group).nunique()`: for each group and column, the number of different values.
- `.gt(1)`: more than 1 different value means the group's raw rows disagree in that column. `.any(axis=1)`: in at least one column.

**What we saw.** Groups whose raw rows were NOT identical: 171 of 345.

**What it means.** About half the copy groups (171 of 345, 50%) would have been missed by a raw-file duplicate test. So the cleaning order matters. That is why duplicates come last in section 4.

**Why this decision.** Evidence-based ordering. Opposite choice: check duplicates on the raw file only if copies were exact copies; they are not.

**Check that it worked.** The number 171 is the check.

**Picture idea.** Redraw: stacked bar with two segments (174 groups identical in raw text, 171 groups that differ only after cleaning); a small table showing one example group's raw values (`Flex` vs `flex`, `PT` vs `Portugal`). Computation: the code in this cell run on `data/acdc_members.csv`.

---

## Q5.4 Which row of a group is the original? (cell 30, fourth block)

**Question (comment).** "Which row is the original? Keep the lowest id of each group; the others are the extra copies."

**Idea in plain words.** Within a group we must keep one row and drop the rest. The rule is: keep the lowest id. Reason: ids run in order of joining, and (see Q5.5) the extra ids are all in the block added after the first 15,000.

**How.**
```
extra = df.assign(id_num=id_num)
          .sort_values("id_num", kind="stable")
          .duplicated(subset=other_cols, keep="first")
          .reindex(df.index)
```
- `.sort_values("id_num", kind="stable")` puts the lowest id first inside each group. `kind="stable"` means rows with equal ids keep their original order.
- `.duplicated(subset=other_cols, keep="first")`: the first row (lowest id) of each group is False (kept); every later row is True (a copy).
- `.reindex(df.index)`: put the results back in the original row order so the mask fits `df`.
- `same_id = df["member_id"].duplicated(keep=False)` marks rows whose id is shared.

**What we saw.** Extra copies: 356, of which 16 repeat the id of their original and 340 carry another id.

**Why this decision.** Keep-the-lowest-id is a rule that gives the same answer on every run. Opposite choice: keep the first row in the file; but the original comes first in the file in only 52% of groups (Q5.5), so file position is no evidence.

**Check that it worked.** 356 = 701 - 345, as in Q5.2.

**Picture idea.** TikZ: a group of three rows with ids 40, 15031, 15031 (the last is the appended repeat). Arrows: "lowest id kept", "dropped". Data-based: none needed.

---

## Q5.5 What evidence says the copies under another id are really copies? (cell 30, last block)

**Question.** "The match across 36 columns is strong, but is there more evidence that the other-id rows are artefacts?"

**Idea in plain words.** If copies were genuine people, their ids would be spread across the id range. If they are an export artefact, their ids should sit in one block. We look at where the ids fall, and at file position.

**How.** `other_id = extra & ~same_id` (extra copies that do not repeat an id). `late = id_num > 15000`. `first_pos` and `pos_of_lowest_id` compare the row position of the lowest-id row in each group with the first row position in the group.

**What we saw.**

| check | result |
|---|---|
| copies under another id: id range | 15,001 to 15,450 |
| all ids | 1 to 15,450, no gaps (True) |
| members with id above 15,000 (not repeated ids) | 449, of which copies: 340 |
| copies under another id with id 15,000 or below | 0 |
| groups where the original (lowest id) also comes first in the file | 52% |

**What it means.** The ids 15,001 to 15,450 are a block of 450 ids added after the first 15,000. Of those, 340 (plus the one special case in Q5.6) are copies of members already listed with an id of 15,000 or below. None of the copies has a low id, and every original keeps a low id. By contrast, file position is useless as evidence: the original comes first only 52% of the time, which is what chance would give. The copies are scattered through the file, unlike the repeated ids, which sit at the end.

**Why this decision.** Several independent hints (all columns equal including exact money, id block, none of the originals in the high block) point the same way. It is an inference, not proof, and the notebook says so. Opposite choice: ACDC tells us that re-joining members get new ids; then we keep them and decide in D2 which record to use.

**Check that it worked.** The no-gaps test (`id_num.nunique() == id_num.max()` is True) shows the ids are a complete 1..15,450 list, so no id was removed.

**Picture idea.** Redraw (matplotlib): x-axis = member id (1 to 15,450), a rug plot or histogram of ids where members are copies (red) vs not (grey). The red marks appear only to the right of 15,000. Computation: reproduce `other_id` as above from `data/acdc_members.csv` after the cleaning, plot `id_num[other_id]`. A second panel: histogram of the row position of copies vs originals (flat for both, showing no pattern).

---

## Q5.6 Decision 9: dropping the rows, and the 15 versus 16 footnote (cells 31-32)

**Question.** "What exactly do we drop? Why is it 16 repeated ids in the output when we only found 15 repeated rows earlier?"

**Idea in plain words.** One rule covers both kinds: in each group of identical rows, keep the lowest id and drop all the others.

**How.** `df = df.loc[~extra].reset_index(drop=True)`: keep rows where `extra` is False; `reset_index(drop=True)` renumbers the rows 0, 1, 2, ... and discards the old index. The `assert` line stops the notebook with an error if ids are not unique or if any row still repeats `other_cols`.

**What we saw.** rows: 15,465 -> 15,109 (dropped 356: 16 repeated ids + 340 copies under another id).

Reconciliation from our own rerun: the file has 15 repeated ids (the 15 rows at the end). One of those ids, `CW015101`, is also a copy of a member with a lower id. Both of its rows (row 606 and the repeat at row 15,464) are therefore dropped. In the notebook's count, both rows fall in the "repeat the id" bucket (because the mask `same_id` marks both rows), giving 16, while the other-id bucket holds 340. Counting by cause it is 15 repeated-id rows plus 341 copies under another id (the 340 plus the first CW015101 row), 356 in total. The CLAUDE.md also says 15 repeats. See Open points, item 6.

**Why this decision.** See Q5.1 to Q5.5. Consequence: every table after this cell is on 15,109 members. That is why some numbers differ by one between sections (82 negative lifetime values before, 81 after).

**Check that it worked.** `assert df["member_id"].is_unique and not df.duplicated(subset=other_cols).any()` passed (the cell ran without error), and the printed line.

**Picture idea.** TikZ waterfall: 15,465 -> minus 16 -> minus 340 -> 15,109 (with a footnote bubble "15 id repeats + 341 other-id copies"). A matplotlib waterfall bar chart from the three numbers works too. Also a small Venn of `extra & same_id`, `extra & ~same_id` (16 and 340 in the notebook's counting).
