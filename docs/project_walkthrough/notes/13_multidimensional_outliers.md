# 13. Multidimensional outliers and anomalies (notebook section 12, bonus option 2, cells 63-66)

Section 8 looked at one variable at a time with the IQR rule. But a member can be ordinary on every single variable and still be unusual in combination (high value with no visits, say). Here we look for members that are unusual in the whole picture. The guide's question for this bonus: should anomalies be **excluded, downweighted, or analysed separately**?

All detection runs on `Zd`, the signed-log, z-scored version of the 14 metric variables from Q12.3 (gaps filled with the median). It is for detection only.

---

## Q13.1 How do the two detection methods work? (cell 64, first part)

**Question.** "What is a k-NN distance score, what is an Isolation Forest, and why use both?"

**Idea in plain words.**
- **k-NN distance** (k nearest neighbours): for each member, find the 10 members most similar to them and take the average distance. If even the nearest neighbours are far away, the member is isolated. High score = unusual.
- **Isolation Forest**: build many random "questions" (pick a random variable, pick a random cut value, split). A member who is unusual is cut off alone after only a few splits; an ordinary member sits in a crowd and needs many splits. The average number of splits needed (over many trees) turns into a score. High score = isolated quickly = unusual.
- We use both so that no finding rests on one definition of "unusual". The first is based on distance to neighbours, the second on how easily random cuts separate the member.

**How.**
- `NearestNeighbors(n_neighbors=11).fit(Zd).kneighbors(Zd)` returns, for each member, the distances to the 11 closest members. The closest is the member itself (distance 0), so `dist[:, 1:]` drops it and `.mean(axis=1)` averages the other 10: `knn_score`.
- `IsolationForest(n_estimators=300, random_state=0).fit(Zd).score_samples(Zd)`: 300 random trees, fixed seed. `score_samples` returns higher numbers for normal points, so the code puts a minus in front: `iso_score = -score_samples`. Higher = more isolated.
- `TOP = 0.01`; `out_knn = knn_score >= knn_score.quantile(1 - TOP)`: flag the top 1% of each score (`quantile(0.99)` is the value that 99% of members are below). The comment says: "a comparison cut, not a claim that 1% are anomalies".
- `out_both = out_knn & out_iso`, `out_any = out_knn | out_iso`.
- `df["knn_score"].rank().corr(df["iso_score"].rank())`: rank correlation of the two scores.

**What we saw.** Printed: flagged by k-NN: 152, by Isolation Forest: 152, by both: 24, by either: 280. Rank correlation of the two scores: 0.81.

**What it means.** 1% of 15,109 is about 151, so each method flags 152 (ties at the cut). The scores broadly agree overall (0.81), but only 24 members are in the top 1% of both: 152 + 152 - 24 = 280 flagged by at least one. So "outlier" depends on the definition. The notebook's challenge statement says exactly that.

**Why this decision.** Two methods, then look at the agreement and disagreement. Opposite choice: one method only (simpler) at the risk of mistaking one method's habits for a finding. The top-1% cut is arbitrary, and the notebook says so.

**Check that it worked.** The arithmetic 152 + 152 - 24 = 280 matches; k = 10 and 300 trees are our parameter choices, not tuned.

**Picture idea.** TikZ for each method on a 2D toy plot: (a) k-NN: a cloud with one far point and arrows to its 3 nearest neighbours drawn long; (b) Isolation Forest: the same cloud with 3 random vertical/horizontal cuts, the lone point separated after 2 cuts while a central point needs many. For the data: reproduce both scores from `data/acdc_members.csv` (steps in cell 64) and scatter `knn_score` vs `iso_score` with the 1% lines, colouring the 24 "both" points.

---

## Q13.2 What do the score histograms and the PCA picture show? (cell 64, chart)

**Question.** "How do I read the three panels, and what is PCA?"

**Idea in plain words.** Panels 1 and 2 are histograms of the two scores with a red vertical line at the top-1% cut. Panel 3 flattens the 14 dimensions to 2 with **PCA** (principal component analysis): it finds the two directions along which members vary most, and plots members on them. It is a map in which distances roughly keep their meaning. The two axes explain 51% of the total variance (the picture title), so half of the information is not on the map.

**How.** `PCA(n_components=2).fit(Zd)`, `pc.transform(Zd)` gives the x, y coordinates; `explained_variance_ratio_.sum()` is the 51%. Three scatter layers: grey = not flagged, orange = flagged by one method, crimson = flagged by both.

**What we saw.**
- k-NN score: one peak around 0.5-0.6, a right tail; the red line at about 2.7. Isolation score: a hump around 0.40, tail to 0.65, red line at about 0.59. Neither shows a gap where flagged members separate from the rest.
- PCA map: several dense grey blobs (one at the upper centre, one at the left, a large one in the middle running to the right), with orange points lying around and between the blobs and along the edges, and crimson points scattered across the middle and right.

**What it means.** The notebook says the flagged members lie along the edges, not as an island, and that the score histograms show no clean gap, so a 1% cut is a comparison choice, not a finding. Our own reading of the PCA map: the grey cloud is not one blob but several, which could already hint at group structure for D2 (Open points, item 14).

**Why this decision.** Without a gap in the scores there is no natural threshold; any cut is arbitrary, so we compare rather than delete.

**Check that it worked.** Not applicable.

**Picture idea.** Existing chart (cell 64). A TikZ picture for PCA: a tilted ellipse of points with two arrows (PC1 long, PC2 short) and the label "keep the directions with the most spread". For the data: colour the PCA map by `plan_tier_clean` to see whether the blobs are tiers.

---

## Q13.3 Who are the flagged members, errors or real? (cell 65)

**Question (comment).** "Who are they? Errors would show up as data-quality flags; real extreme members as extreme values of real variables."

**Idea in plain words.** Compare three groups (flagged by both, flagged by either, not flagged) on three questions: how often do they carry a data-quality flag (errors)? how often are they in the top 1% of lifetime value (real big customers)? and what are their typical value, tenure and visits?

**How.** `top_value = lifetime_value >= lifetime_value.quantile(0.99)`. For each group mask `m`: `df.loc[m, [flag columns]].any(axis=1).mean()` is the share with at least one of `dates_inconsistent`, `visits_extreme`, `visits_repaired`; `top_value[m].mean()` the share in the top 1%; `df.loc[m, "is_active"].mean()` the share active; medians of three columns. A second table, `Zd[df["out_any"]].abs().mean()`, shows the average absolute z-score of the flagged members on each variable (which variables make them unusual).

**What we saw.**

| | flagged by both | flagged by either | not flagged |
|---|---|---|---|
| members | 24 | 280 | 14,829 |
| % with a data-quality flag | 25.0 | 20.4 | 2.4 |
| % in the top 1% of lifetime_value | 20.8 | 15.4 | 0.5 |
| % active | 29.2 | 42.5 | 25.3 |
| median lifetime_value | 20,212.5 | 9,148.5 | 1,614.8 |
| median tenure_days | 737.0 | 662.0 | 278.0 |
| median total_visits | 114.5 | 88.5 | 35.0 |

Mean absolute z-score of the flagged members, top six: lifetime_value 2.2, event_space_hours 1.8, entitled_visits_last_period 1.6, guest_passes_issued 1.5, avg_weekly_visits 1.4, tenure_days 1.3.

**What it means.** The flagged members are of two kinds: (1) real extreme members, 15.4% of the flagged are in the top 1% of value against 0.5% of the others, with median value 9,149 and tenure 662 days against 1,615 and 278; (2) members with a data problem, 20.4% carry a data-quality flag (25.0% of those flagged by both) against 2.4% of the others. The members are unusual mostly on value and add-on use. Note: the table has 14,829 + 280 = 15,109, so the groups are complete. The "flagged by both" group has only 24 members, so percentages move in steps of about 4% (one member = 4.2%).

**Why this decision.** The evidence says "mixed", so neither deleting nor ignoring is right (Q13.4). Opposite choice: if almost all flagged members carried data flags, deleting them would be justified.

**Check that it worked.** The row counts add up to 15,109.

**Picture idea.** Redraw (matplotlib): two grouped bars (flagged either vs not flagged) for "% with a data-quality flag" (20.4 vs 2.4) and "% in the top 1% of value" (15.4 vs 0.5), with ratio annotations (15.4 / 0.5 is about 31 times, 20.4 / 2.4 is about 8.5 times). Data: reproduce `out_any` from cell 64.

---

## Q13.4 Decision: exclude, downweight or analyse separately? (cell 66)

**Question.** "What do we actually do with the flagged members?"

**Idea in plain words.** Do not delete them and do not ignore them. Most look like real and valuable members, so a segmentation that drops them loses what ACDC cares about. The ones with a data flag can still pull a distance-based method.

**How, what we saw.** The plan for Deliverable 2, from the notebook:
1. Keep everyone in the main run, with a transformation or cap for the long tails.
2. Rerun the clustering without the flagged members and check whether the clusters change.
3. Give ACDC the 24 members flagged by both as a short list to check, and analyse the high-value ones separately.
Also: the largest `lifetime_value` is about 3.4 million against a median of about 1.6 thousand, so a few members can dominate the value variable.

**Why this decision.** Evidence from Q13.3. "Analyse separately" means describing them as their own small group instead of forcing them into a cluster. Opposite choice: exclude them if the rerun shows the clusters are unstable because of them.

**Check that it worked.** Not yet testable: the rerun is a D2 task.

**Picture idea.** TikZ decision flow: flagged member -> data flag? -> yes: check with ACDC / rerun without; no: real extreme member -> keep, cap or analyse separately. Counts: 24, 280, 20.4%, 15.4%.
