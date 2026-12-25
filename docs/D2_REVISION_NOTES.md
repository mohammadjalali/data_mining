# D2 revision notes (written 25 December 2026)

## Where things are

| What | Where |
|---|---|
| Report PDF | `report/main.pdf` |
| Report text | `report/sections/*.tex` (layout and font in `report/main.tex`) |
| Build the report | `cd report && make -B` |
| Notebooks (run in order 01 to 04) | `notebooks/Group37_Clustering_Code/` |

Report: 1 contents page, 7 pages of content (limit 10), 1 page of annexes.

**Not committed yet:** notebook 04, the new tests in notebook 03, the report changes, the report
figures and this note. The last pushed commit is `b63720c`.

The report figures are copies of notebook outputs. If you change a chart in a notebook, the report does
**not** update by itself.

---

## 1. Check PCA and t-SNE (notebook 04)

### PCA
- [ ] Two components keep 61% of the variance. Is that enough for you to show one 2D picture?
- [ ] PC1 is mostly activity, PC2 mostly value per visit. Check this in the correlation heatmap (2.2).
- [ ] Segments 1 and 4 are apart. Segments 2, 3, 5 and 6 mix.
- [ ] Not checked yet: does the third component (73% in total) separate 2, 3, 5 and 6 better?

### t-SNE
- [ ] Compare perplexity 5, 30 and 50 (3.1). Do the same segments stay together?
- [ ] Not checked yet: run another random seed. Lab 13 does this. If the picture changes a lot, do not
      rely on it.
- [ ] Not checked yet: why are there many small islands? My guess is columns with few values
      (`plan_tier`, `n_renewals`). Colour the map by these columns to test it.
- [ ] Do not read distances between islands or their size. They mean very little.

**"Good enough" means:** the pictures agree with the numbers (silhouette 0.31: real groups that overlap).
They are not proof that the segments are correct.

The report shows only the PCA picture. It mentions t-SNE in one sentence (section 3.3).

---

## 2. Check the suggestions (report section 4)

Ask three questions for each one:
1. Which number in our data supports it?
2. Could ACDC really do it?
3. How would they know it worked?

These are the weakest points. Change or remove what you cannot defend.

| Suggestion | Problem |
|---|---|
| Segment 4: offer a smaller plan or a pause | It could lower income from members who are happy to pay. We do not know why they do not come. |
| Segment 4: "some may be old accounts" | A guess. "Active" only means the record has no end date. |
| Segment 2: reward renewals | 79% of this segment has already left. |
| Segment 5: trial day for guests, guest pass packs | We have no data on guests who became members. |
| Segment 6: one contact person | No data supports it. It is an idea only. |
| Loyalty points | No data supports it, and we have no costs. |
| Win back members who left | We do not know why they left. |

Also remember:
- Segments 5 and 6 have few active members (248 and 170).
- The top 1% of members hold 41% of lifetime value, so value shares depend on a few accounts.

---

## 3. Revise the report

- [ ] Read it once from start to end. Change sentences that do not sound like you.
- [ ] Check the segment names.
- [ ] Check the numbers you will talk about in the defence.
- [ ] Decide about the font (now Carlito; Times is the other option). Joseth may need Carlito installed.
- [ ] Room for about 3 more pages. Useful: value and behaviour heatmaps, the merge dendrogram and the
      table of 20 combinations. Also a short part on PCA and t-SNE if you keep both.
- [ ] Ask if the course has a report template.

### Before handing in
- [ ] Fill the bracketed lines in the annexes (AI checks, contributions, signatures).
      The AI statement says Claude drafted the full text. Your course says your own work must be larger.
- [ ] Check the name: the report says **Mohammad Arani**, your Git name is **Mohammad Jalali**.
- [ ] Rename the PDF to `Group37_Clustering_Report.pdf`.
- [ ] Join the four notebooks into one `Group37_Clustering_Code.ipynb` and run it from top to bottom.
      `scripts/make_submission.py d2` still looks in the old place.

---

## 4. Smaller open items

- Notebook 01 has 4 type errors.
- Notebook 01 has no written reason for leaving gender, country and industry unfilled.
- We did not test whether filled values or extreme members change the final segments.
- Stability is checked for the final segments only, not for value and behaviour.
- `CLAUDE.md` still says D2 has not started, and to keep the GitHub check passing. The check is disabled.

---

## Order for tomorrow

1. Run notebook 04 and do section 1.
2. Go through the suggestions table in section 2.
3. Edit the report text.
4. Commit.
