# 12. Why scale matters for Deliverable 2 (notebook section 11, cells 57-62)

Clustering needs a distance between two members. The usual one is **Euclidean distance**: take the difference on every feature, square each difference, add them up, take the square root. Because each difference is squared and added, a feature with a huge numeric range can decide the distance alone. This section measures that on our own data and shows the fix, and then a second problem (many variables).

---

## Q12.1 Does one feature dominate the distance? The 88% vs 15% demonstration (cells 57-58)

**Question.** "What does 'share of the squared distance' mean, and where does 88% vs 15% come from?" (The notebook prints 88%. If you remember 89%, the saved output says 88%, from `share['raw units'].max()` formatted with `:.0%`.)

**Idea in plain words.** Pick two random members. For each feature compute (difference)^2. Add them up. Ask: what share of that total comes from each feature? Do this for 5,000 random pairs and average the shares. If one feature takes most of the total, the other 13 hardly matter for the clustering. Then repeat after **z-scoring**, which puts all features on a comparable scale.

**How, line by line.**
- `X = df[metric_features].fillna(df[metric_features].median())`: fill gaps with the median, only for this demonstration (the real fill-in is a D2 choice).
- `Z = (X - X.mean()) / X.std()`: **z-score**. For each column, subtract its mean and divide by its standard deviation. The result has mean 0 and standard deviation 1. "Z = 2" means "two standard deviations above average". Units (euros, days, hours) disappear.
- `rng = np.random.default_rng(1)`: a random number generator with a fixed seed, so the result is reproducible.
- `pick_a = rng.integers(0, len(X), 5000)`: 5,000 random member positions.
- `pick_b = (pick_a + rng.integers(1, len(X), 5000)) % len(X)`: add a random shift between 1 and N-1 and wrap around with `%` (modulo, the remainder). A shift of at least 1 means member b is never the same as member a, so no pair has distance 0 (which would divide by 0 in the share).
- `distance_share(M)`: `M.to_numpy()[pick_a] - M.to_numpy()[pick_b]` is the 5,000 x 14 table of differences; `** 2` squares them; `sq / sq.sum(axis=1, keepdims=True)` divides each row by its total (each row now sums to 1); `.mean(axis=0)` averages over the 5,000 pairs. The output is one share per feature.
- A horizontal bar chart shows both versions side by side (`raw units` vs `after z-score`), sorted by the raw share.

**What we saw.** Printed: "in raw units, the top feature (lifetime_value) carries 88% of the distance; after scaling the largest share is 15%."

Chart values (read from the picture, approximate):

| feature | raw units | after z-score |
|---|---|---|
| lifetime_value | about 88% | about 0.6% |
| tenure_days | about 7.5% | about 9.7% |
| recency_days | about 1.5% | about 7% |
| total_visits | about 1.5% | about 6% |
| meeting_room_hours | about 0.3% | about 1% |
| age | about 0.1% | about 15% (the largest) |
| n_colleagues_on_account, entitled, actual, plan_days, n_renewals | near 0 | each about 9% to 10% |
| guest_passes_issued, event_space_hours, avg_weekly_visits | near 0 | about 4%, 3.5%, 5% |

**How to read it.** The blue bar (raw) is a single long bar at lifetime_value; all other blue bars are tiny. The orange bars (after z-score) are all of similar length, so every feature takes part.

**What it means.** In raw units, `lifetime_value` (range up to 3.4 million) is the whole clustering; all other 13 variables together carry about 12%. After z-scoring, no feature takes more than 15%. Note the strange orange bar for `lifetime_value` (about 0.6%): because of its extreme skew, standardising leaves most members very close together with only a few far away, so in a typical random pair this feature contributes little. That shows that z-scoring fixes the units but not the skew (Q12.2).

**Why this decision.** Standardise before any distance-based method (k-means, hierarchical, DBSCAN). Opposite choice: skip scaling only if all features already share a natural unit (for example all are percentages).

**Check that it worked.** After scaling, the largest share drops from 88% to 15%. The pairs are the same in both calculations (same `pick_a`, `pick_b`), so it is a fair comparison. A weakness: one random seed, one sample of 5,000 pairs, and the median fill-in; shares would change a little with another seed, not the message.

**Picture idea.** Existing chart (cell 58). For the concept: TikZ with two members as points in a 2D plane (axes euros and days). Left: euros axis 0..3,000,000 and days axis 0..1,000, the distance arrow is nearly horizontal ("only euros matter"). Right: both axes in z-scores, the arrow has both components. Alternatively a matplotlib stacked 100% bar: one bar for "raw units" and one for "z-score", each split into the 14 features. Computation: exactly `distance_share` on `data/acdc_members.csv` after the repairs.

---

## Q12.2 Does scaling fix skew, and what is redundancy? (cell 59)

**Question.** "Is z-scoring enough? And what is the '|r| above 0.9' rule?"

**Idea in plain words.**
- **Skew survives scaling.** Z-scoring only shifts and rescales. A long right tail is still long. So a log (or similar) transform has to come before the scaling. Exception: when the extreme members are the important rare cases (our top-value members), prefer capping to removal.
- **Redundancy.** If two features are nearly the same (|r| above 0.9), one of them is not needed. `entitled_visits_last_period` and `plan_days_per_week` correlate at 0.91 (Q9.1), because the plan sets the entitlement.

**How, what we saw.** Markdown only. A **cap** (also called winsorising) limits values above a chosen percentile to that percentile, for example 99%.

**Why this decision.** D2 order: fill gaps -> transform (log or signed log) -> cap if needed -> z-score -> distance. Opposite choice: use a rank-based or robust scale instead; also valid. `plan_days_per_week` can only be 2, 3, 5 or 7, so keeping it may be simpler than the entitlement; the notebook leaves "which one" open.

**Check that it worked.** Not applicable.

**Picture idea.** matplotlib, three histograms of `lifetime_value` side by side: raw (one spike near 0 and a long tail), z-scored (the same shape, different axis numbers), and log-transformed then z-scored (a spread-out bell). This shows "scaling alone does not fix skew". Computation: `np.log1p(df.lifetime_value.dropna().clip(lower=0))` for the third panel (negatives need the signed log of Q12.3).

---

## Q12.3 What is the curse of dimensionality, and what do we see in our data? (cells 60-62)

**Question.** "Why would more variables make members look more alike? What does 'spread of distances (std / mean)' measure?"

**Idea in plain words.** Every variable we add enlarges the space. In a large space, the distances from one member to all others become similar: everybody is about equally far away, so "near" and "far" lose their meaning, and clustering that relies on distance loses its power. We measure it: for a member, look at the distances to all other members; compute the spread (standard deviation) relative to the average (std / mean). If this ratio shrinks as we add variables, distances are becoming alike.

**How, line by line.**
- `signed_log(M) = np.sign(M) * np.log1p(M.abs())`: take log of the absolute value plus 1 (`log1p(x) = log(1 + x)`, safe at 0) and put the original sign back. It tames the long right tails and also works for the negative values (the 81 negative lifetime values). It is used here only for the demonstration.
- `Zd`: signed log of the 14 metric variables (gaps filled by the median), then z-scored.
- `flags_z`: the nine yes/no flags as 0/1, z-scored. `Zall = pd.concat([Zd, flags_z], axis=1)`: 14 + 9 = 23 columns.
- For `n_vars in [2, 4, 8, 14, 23]`: take the first n columns, pick 200 random members `q`, compute their distance to everyone with `np.linalg.norm(block - block[q], axis=1)` (Euclidean length of the difference vector), drop zero distances, compute `dist.std() / dist.mean()`, and take the median over the 200 members.

**What we saw.**

| variables used | spread of distances (std / mean), median over 200 members |
|---|---|
| 2 | 0.6 |
| 4 | 0.4 |
| 8 | 0.3 |
| 14 | 0.3 |
| 23 | 0.3 |

**What it means (the notebook's reading).** The relative spread falls from 0.6 with 2 variables to 0.3 with 8 and stays near 0.3 up to 23. The effect is modest here (we are far from hundreds of variables) but the direction is clear. Variables that carry little structure, such as the nine add-on flags that are mostly 0, make members look more alike. So D2 should use a small set of variables per perspective (value, behaviour, lifecycle) instead of all 23 at once, chosen by the relevance and redundancy results of Q11.

**Caveat (Open points, item 13).** "The first n variables" means the first columns in list order (age and n_colleagues for n = 2, then plan_days and tenure for n = 4, and so on). So the table changes both the number and the kind of variables. Also the values are rounded to one decimal, so 0.3 hides small differences between 8, 14 and 23. The pattern is plausible, but this table alone does not prove that dimension, rather than which variable was added, causes the drop.

**Why this decision.** To justify a small set of variables per perspective with our own data. Opposite choice: use all variables with a dimension-reduction method such as PCA; that is possible, but PCA is not what the notebook tested here.

**Check that it worked.** Not applicable (demonstration).

**Picture idea.** Redraw (matplotlib): a line chart of the table (x = number of variables, y = std/mean), with a second line for random-noise columns appended to the first 2 real variables (add `rng.normal(size=(N, k))` columns), which would isolate the pure effect of dimension. Also a TikZ classic: points in 1D (a line, close together), 2D (a square) and 3D (a cube), the share of points near the centre shrinking.
