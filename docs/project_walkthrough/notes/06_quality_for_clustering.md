# 06. What data quality means for clustering (notebook section 5, cell 33)

This section is a single table with no code. It connects each quality problem to a clustering consequence and says who handles it: this notebook or Deliverable 2.

---

## Q6.1 Why do quality problems matter for clustering, and what is left for Deliverable 2? (cell 33)

**Question.** "We cleaned a lot. What did we deliberately NOT do, and why?"

**Idea in plain words.** Clustering groups members by distance. Distance treats every number as real. So a placeholder looks like an extreme member, a spelling variant looks like a new category, a single impossible point drags a mean-based algorithm (k-means) away from the real structure. We repair only what other columns let us repair with certainty, and leave guesses (imputation, transformation, scaling, encoding) to Deliverable 2, where they can be compared on results.

**How.** Markdown table. Our reading of each row:

| Quality issue | Why it threatens clustering | Handled here | Left for D2 |
|---|---|---|---|
| Spelling variants | each variant becomes its own category after one-hot encoding (one 0/1 column per label) | merged (Q2.5) | encode |
| Placeholders (999, -1, 0) | they look like real numbers, so a missing value looks like an extreme member | converted to missing and flagged (Q4.2, Q4.6, Q4.9) | choose the fill-in (median, k-NN) and compare |
| Impossible values | single points pull a mean-based algorithm | set to missing (Q4.7, Q4.8) | decide cap vs transform for the real outliers |
| Missing values | most algorithms cannot run with gaps | counted, mechanism checked (Q4.12) | impute inside the pipeline |
| Skewed tails and different scales | distance is dominated by the largest-range variable | measured (Q8.2, Q12.1) | transform and scale |
| Flagged rows (dates, extreme visits) | kept on purpose | flagged (Q4.3) | test whether clusters change without them |

**What we saw.** Numbers behind each row: 107 raw labels (12 + 19 + 33 + 43) became 27 categories (3 + 5 + 8 + 11), 3,352 members (21.7%) broke at least one rule, 18.0% of `lifetime_value` unknown after repairs, 63% of members flagged by the IQR rule combined with missing values (Q8.2, with a caveat), the top raw feature carries 88% of the squared distance (Q12.1).

**Why this decision.** "Impute inside the pipeline" means: fill the gaps using training information only inside the modelling steps, so the fill-in does not leak information and can be compared across methods. Decisions that depend on the model should be made with the model, not before.

**Check that it worked.** Not applicable. The table is a plan.

**Picture idea.** TikZ pipeline: raw data -> (D1: repair and flag) -> clean table with gaps -> (D2: impute, transform, scale, encode) -> model-ready matrix -> clustering. Colour D1 boxes one colour and D2 boxes another.
