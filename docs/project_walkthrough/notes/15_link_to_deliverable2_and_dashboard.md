# 15. From this notebook to Deliverable 2, and the dashboard bonus (notebook sections 14 and 15, cells 70-72)

---

## Q15.1 What does each finding mean for clustering? (cell 70)

**Question.** "What do we hand over to Deliverable 2?"

**Idea in plain words.** A table that turns each finding into a to-do for the clustering.

**How.** Markdown table, with our reading.

| Finding here | Consequence for clustering | Where it came from |
|---|---|---|
| Placeholders and impossible values were a large share of rows (3,352 members, 21.7%) | fill-in must happen inside the modelling pipeline; rerun without the flagged rows | Q3.1 |
| Skewed, long-tailed value and usage variables (skew up to 38) | transform (log) or cap before scaling; keep the high-value members | Q8.2, Q8.3 |
| One feature dominates raw distance (88% from `lifetime_value`) | standardise before any distance-based method (k-means, hierarchical, DBSCAN) | Q12.1 |
| Tier explains part of value and usage, not all (eta squared 0.40 and 0.04) | tier alone is not a segmentation; behaviour and lifecycle add information | Q9.5, Q11.2 |
| `is_active` does not equal engaged (847 of 3,875 active members idle for 180+ days) | a lifecycle perspective needs recency, not the end-date flag | Q9.6 |
| Negative lifetime values (81 in the final table; 82 before the copies were removed) | a log transform needs positive values: signed log or a shift, or analyse them separately; do not drop silently | Q3.6, Q12.3 |
| Multivariate outliers (280 flagged by one of two methods, 24 by both) | keep them in the main run, rerun without them, compare the clusters | Q13.4 |
| Many add-on flags | binary features need a suitable distance or encoding; treat add-on breadth as its own perspective | Q10.3, Q12.3 |

Words: **DBSCAN** is a density-based clustering method (groups points that are packed closely together, labels isolated points as noise). **Hierarchical clustering** builds a tree of nested groups. **k-means** puts members in k groups around k centres, using squared distances (so it is the most sensitive to outliers and scale). We only name them here; the course covers them.

**Why this decision.** Each row follows from evidence earlier in the notebook, which is what makes the plan defensible. The note about 81 vs 82 negative values: the one extra negative value was in a row that was a copy and was dropped (cell 53 text; the number 81 itself is not printed by a cell, but our rerun confirms 81).

**Check that it worked.** Not applicable.

**Picture idea.** TikZ: arrows from each "finding" box on the left to a "D2 action" box on the right (the table as a flow diagram), colour by kind (clean, transform, scale, select, validate).

---

## Q15.2 What did we deliberately NOT do? (cell 70, last paragraph)

**Question.** "Imputation, capping, transforms, scaling, encoding, feature selection, clustering: why not now?"

**Idea in plain words.** Each of these changes the data in a way the model should justify, and choices are better compared on results than fixed in advance. Example: fill the missing `lifetime_value` with the median or with k-NN, run the clustering both ways, and see whether the segments change.

**How, what we saw.** Text only. See file 06 for the split of responsibilities.

**Why this decision.** Student contribution must exceed AI contribution and every data decision needs a reason (CLAUDE.md). A decision with no stated reason in the notebook is unfinished.

**Check that it worked.** Not applicable.

**Picture idea.** The pipeline diagram of Q6.1 with this notebook's boundary drawn as a vertical line.

---

## Q15.3 What does the export cell do, and what is the dashboard? (cells 71-72)

**Question.** "Why save a CSV, and what is `paying_but_absent`?"

**Idea in plain words.** The dashboard (Streamlit and Plotly) cannot run the notebook, so the notebook writes the analysis-ready table, and the dashboard reads it. A manager can filter and compare members in a browser, for example to look at H2. This is bonus option 3 of the guide. The claim in the notebook: unknown values stay empty and are left out of every statistic; heat-map cells with fewer than 20 members are hidden; log scales show only positive values; a "hide the top 1%" option stops a few large values from squashing every chart.

**How.**
- `premium = ...isin(["dedicated_desk","full_time"])`; `export = df.assign(paying_but_absent=...)`: `assign` adds a column to a copy. The rule is the same as H2.
- `export_cols`: a list of 41 columns (identifiers, demographics, plan, dates, usage, engineered features, the four quality flags, `paying_but_absent`).
- `export[export_cols].to_csv("../data/acdc_members_analysis_ready.csv", index=False)`: `index=False` leaves out the row numbers.

**What we saw.** Printed: "15,109 members x 41 columns saved; 1,128 flagged as paying but absent". The 1,128 equals the H2 size in Q14.3.

**Why this decision.** One rule in two places is the safest way to keep the dashboard figure and the hypothesis figure equal. Note that the generated CSV is git-ignored and that the CI checks the notebook runs.

**Check that it worked.** 1,128 matches H2. The screenshots in `dashboard/screenshots/` (distributions, compare, drill_down) are embedded in cell 71.

**Picture idea.** Existing screenshots from cell 71. Optionally a TikZ data-flow: notebook -> analysis_ready.csv -> `dashboard/app.py` -> browser filters.
