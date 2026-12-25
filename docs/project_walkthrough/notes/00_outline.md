# Outline of the teaching notes for `notebooks/Group37_EDA_Code.ipynb`

77 question-and-answer entries in 15 files, plus an open-points file. Each entry has: Question, Idea in plain words, How, What we saw, Why this decision, Check that it worked, Picture idea. All numbers come from the saved notebook outputs, except lines marked "our own check" (we re-ran cells with extra code, and the notes say so).

Entry ids look like Q3.6 = file 03, entry 6.

## Sections and entries

### 01_load_and_first_look.md (notebook sections 1-2, cells 0-7)
- Q1.1 What are we even trying to do? (business goal, three perspectives)
- Q1.2 Why do we keep an untouched copy `df_original`? (read_csv with `;`, `.copy()`)
- Q1.3 What does `df.info()` tell us before any chart?
- Q1.4 What do the minimum and maximum in `describe()` reveal?

### 02_quality_checks.md (section 3, cells 8-17)
- Q2.1 Why "four checks plus a placeholder scan"?
- Q2.2 Are there missing values, even hidden ones? (blank strings, NaN)
- Q2.3 Which text columns are really numbers or dates? (the digit-shape trick)
- Q2.4 Do category columns contain several spellings of one thing?
- Q2.5 Decision 1: how do we merge the variants? (`norm`, maps, `canon`)
- Q2.6 Decision 2a: how do we turn `lifetime_value` text into a number?
- Q2.7 Decision 2b: why parse dates with two explicit formats? (pandas 3 trap, NaT)
- Q2.8 Decision 3: what does 1970-01-01 mean, and what are `snapshot_date` and `is_active`?

### 03_impossible_values_rules.md (section 4, cells 18-22)
- Q3.1 How do we find impossible values "with rules, not by eye"? (rule register chart)
- Q3.2 What are `tenure_days` and `snapshot_date`?
- Q3.3 What is `expected_recency` and why do we recompute it?
- Q3.4 Is 999 a real gap or a placeholder?
- Q3.5 Is `lifetime_value == 0` real?
- Q3.6 Is a negative value just a flipped sign? (the example question)
- Q3.7 Does each tier have one plan length? (cross-table)
- Q3.8 What do the smaller rules mean one by one? (rule-by-rule action table)

### 04_repairs_and_missing_data.md (section 4, cells 22-29)
- Q4.1 What is the decision table and how do we read it?
- Q4.2 How is `recency_days` built?
- Q4.3 Which odd rows do we flag but not change?
- Q4.4 How do we restore the plan length from the tier?
- Q4.5 How is `total_visits` repaired, and is it in the table?
- Q4.6 What do we do with `n_colleagues_on_account == -1`?
- Q4.7 What happens to the hours and guest-pass columns?
- Q4.8 What about the remaining columns (entitlement, renewals, age, gender, country)?
- Q4.9 What exactly do we do with the two `lifetime_value` oddities?
- Q4.10 Did the repairs do what we claimed? (check table)
- Q4.11 What did the repairs do to the distributions? (before/after boxplots, symlog)
- Q4.12 Is the missing data random? (MCAR, MAR, MNAR)

### 05_duplicates.md (section 4, cells 30-32)
- Q5.1 Is a repeated `member_id` an error? (`duplicated(keep=False)`)
- Q5.2 Can the same member appear under two different ids?
- Q5.3 Would the same test have worked on the raw file? (171 of 345)
- Q5.4 Which row of a group is the original? (keep lowest id)
- Q5.5 What evidence says the copies under another id are really copies?
- Q5.6 Decision 9: dropping the rows, and the 15 versus 16 footnote (15,465 -> 15,109)

### 06_quality_for_clustering.md (section 5, cell 33)
- Q6.1 Why do quality problems matter for clustering, and what is left for Deliverable 2?

### 07_metric_vs_nonmetric.md (section 6, cells 34-35)
- Q7.1 Which variables are metric, which are not, and why does the split matter?

### 08_univariate_exploration.md (section 7, cells 36-41)
- Q8.1 What does each metric variable look like? (histogram and boxplot grid)
- Q8.2 How skewed is each variable, and how many members are "outliers"? (skew, median vs mean, 63%)
- Q8.3 Are the extreme `lifetime_value` members errors, or our best members?
- Q8.4 How are the categories and add-ons distributed?

### 09_bivariate_exploration.md (section 8, cells 42-48)
- Q9.1 Which numeric variables move together (Pearson)?
- Q9.2 Why compare Pearson with Spearman? (0.13 vs 0.93)
- Q9.3 What do the actual points look like? (hexbin)
- Q9.4 How do categories relate to each other?
- Q9.5 Is behaviour just a function of the tier?
- Q9.6 Do active and ended members behave differently? Is "active" engaged?
- Q9.7 What cautions apply before we call anything a segment?

### 10_feature_engineering.md (section 9, cells 49-53)
- Q10.1 Which new variables do we build, and what question does each answer?
- Q10.2 What is `utilization_ratio`?
- Q10.3 What is `addon_breadth`?
- Q10.4 What is `value_per_visit`?
- Q10.5 What is the RFM score and how is it built?
- Q10.6 What do the engineered features show that raw columns do not?

### 11_relevancy_and_redundancy.md (section 10, cells 54-56)
- Q11.1 Which numeric variables repeat each other (redundancy)?
- Q11.2 Which categories explain value and usage (relevancy, eta squared)?
- Q11.3 What do we keep and what do we leave out?

### 12_scaling_and_dimensionality.md (section 11, cells 57-62)
- Q12.1 Does one feature dominate the distance? (88% vs 15%)
- Q12.2 Does scaling fix skew, and what is redundancy?
- Q12.3 What is the curse of dimensionality, and what do we see in our data?

### 13_multidimensional_outliers.md (section 12, cells 63-66)
- Q13.1 How do the two detection methods work? (k-NN, Isolation Forest)
- Q13.2 What do the score histograms and the PCA picture show?
- Q13.3 Who are the flagged members, errors or real?
- Q13.4 Decision: exclude, downweight or analyse separately?

### 14_hypotheses.md (section 13, cells 67-69)
- Q14.1 How do we turn a guess into a number, and how do we read the table?
- Q14.2 H1 established high-value members
- Q14.3 H2 paying but absent premium members
- Q14.4 H3 engaged regulars
- Q14.5 H4 short-stay light users
- Q14.6 H5 add-on heavy members
- Q14.7 How many clusters do we expect, and what is the middle group?

### 15_link_to_deliverable2_and_dashboard.md (sections 14-15, cells 70-72)
- Q15.1 What does each finding mean for clustering?
- Q15.2 What did we deliberately NOT do?
- Q15.3 What does the export cell do, and what is the dashboard?

### 16_open_points.md
19 items: things that look wrong or unexplained (the most important are items 1, 2, 3, 4, 9 and 11).

---

## Pictures to draw

"CSV" means `data/acdc_members.csv`. "Clean table" means the CSV after the repairs of section 4 and the duplicate drop, as produced by running the notebook up to cell 32, or `data/acdc_members_analysis_ready.csv` for the engineered columns. Chart style (project rule): white background, no grid, no frame, one-sided heatmaps, legends off the data.

### Pictures already in the notebook (read them, do not redraw unless noted)
| cell | picture | what it shows | entries |
|---|---|---|---|
| 19 | bar chart "Members affected by each rule" | 20 rules, counts and shares; 3,352 members (21.7%) break at least one | Q3.1 |
| 26 | four before/after boxplots (symlog) | age, meeting_room_hours, total_visits, lifetime_value | Q4.11 |
| 28 | two panels | share of members with a gap; phi correlation of gaps (all about 0) | Q4.12 |
| 37 | histogram + boxplot grid | only 7 of 14 variables (see open point 11) | Q8.1 |
| 41 | six countplots | tier, gender, country, industry, team, active | Q8.4 |
| 43 | Pearson heatmap | |r| >= 0.5 annotated | Q9.1 |
| 44 | three hexbins | value vs tenure, value vs visits, actual vs entitled | Q9.3 |
| 45 | three stacked proportion bars | active by tier, team by industry, tier by country | Q9.4 |
| 46 | six small-multiple boxplots | measures by tier | Q9.5 |
| 52 | six panels | utilization by tier and status, tenure by status, add-ons, value per visit, RFM, value vs usage | Q10.2-Q10.6 |
| 55 | rank-correlation heatmap and eta squared bars | redundancy and relevancy | Q11.1, Q11.2 |
| 58 | bars of distance share, raw vs z-score | 88% vs 15% | Q12.1 |
| 64 | two score histograms and a PCA map | outliers | Q13.1, Q13.2 |
| 71 | three dashboard screenshots | dashboard | Q15.3 |

### Pictures to draw with TikZ (concept diagrams, no data)
| id | idea |
|---|---|
| T1 (Q1.1) | three overlapping circles: value, behaviour, lifecycle, merged into one segmentation |
| T2 (Q1.2) | df_original (frozen) and df (repaired), both feeding "before vs after counts" |
| T3 (Q2.1) | cleaning flow: missing, types, labels, placeholders and impossible values, duplicates, with the count each finds |
| T4 (Q2.7) | calendar: 2021-08-01 read day-first becomes 2021-01-08 (wrong); explicit format keeps it |
| T5 (Q2.8) | number line: 1970 placeholder far left (grey) vs 2021 to 2024 on the right |
| T6 (Q3.2) | timeline: start, end (or snapshot arrow), bracket "tenure_days" |
| T7 (Q3.8, Q4.1) | decision tree: repair, set to missing, flag, with counts at the leaves |
| T8 (Q4.12) | MCAR, MAR, MNAR toy grids (grey squares = missing) |
| T9 (Q5.2 to Q5.6) | two table rows identical except the id; waterfall 15,465 - 16 - 340 = 15,109 with the "15 + 341" footnote |
| T10 (Q6.1, Q15.2) | pipeline: D1 repair and flag, D2 impute, transform, scale, encode, cluster |
| T11 (Q7.1) | variable-type tree: metric vs non-metric (nominal, ordinal, binary) |
| T12 (Q8.2) | right-skewed curve with median left of mean, arrow "the tail pulls the mean" |
| T13 (Q9.3) | hexagonal grid over a scatter plot, hexagons coloured by count |
| T14 (Q9.7) | three icons: snapshot (selection bias), dice (spurious), triangle tier-tenure-value (confounding) |
| T15 (Q10.1 to Q10.5) | five feature boxes with formula; gauge for utilization; plug icons for add-ons; RFM as three percentile axes then an average |
| T16 (Q12.1) | two members as points: raw axes (arrow almost horizontal) vs z-score axes (arrow has both parts) |
| T17 (Q12.3) | points in 1D, 2D, 3D (line, square, cube): distances become alike |
| T18 (Q13.1) | k-NN (arrows to 3 nearest neighbours) and Isolation Forest (random cuts isolate a lone point fast) on a 2D cloud |
| T19 (Q13.2) | PCA: tilted ellipse with two arrows PC1, PC2 |
| T20 (Q14.7) | three perspectives x three levels merged into 4 to 6 segments |
| T21 (Q15.1) | finding -> D2 action arrow diagram |

### Pictures to re-draw from the data (matplotlib), with the computation
| id | entry | chart | computation |
|---|---|---|---|
| M1 | Q1.3, Q2.2 | bars of % missing per column, before and after repairs | `df.isna().mean()*100` on the CSV, and on the clean table |
| M2 | Q1.4 | min-median-max dumbbells for nine variables with a "possible range" band | `df[cols].agg(['min','median','max'])` on the CSV, symlog axis |
| M3 | Q2.3 | bar chart of digit-shape counts per column | the `\d -> 9`, `[A-Za-z]+ -> a` replace and `value_counts` of cell 10 |
| M4 | Q2.4, Q2.5 | raw 33 country labels vs 8 clean ones; same for tier | `value_counts` before and after the maps of cell 13 |
| M5 | Q2.7 | bars 5,252 / 3,940 / 4,607 (dates misread by the shortcut) | cell 15 comparison |
| M6 | Q2.8 | timeline of 60 random members (start to end or snapshot), snapshot line; plus density of `days_to_extract` by `is_active` | cell 17 columns |
| M7 | Q3.3, Q3.4 | scatter reported `days_since_last_visit` (excluding 999) vs recomputed recency, 999 rows as a band | `expected_recency` of cell 19 |
| M8 | Q3.5 | overlapping histograms of `tenure_days` for `lifetime_value == 0` vs `> 0` | cell 21 masks |
| M9 | Q3.6 | histogram of `abs(lifetime_value)` for the 82 negatives vs positive values of hot_desk and flex; scatter of visits vs value for negatives | `df.loc[df.lifetime_value<0]`; also co-occurrence with negative visits |
| M10 | Q3.7 | annotated heatmap of `pd.crosstab(plan_tier_clean, plan_days_per_week)` | cell 21 |
| M11 | Q3.1 | rule co-occurrence heatmap `R.T @ R` with `R = pd.concat(rules, axis=1).astype(int)` | cell 19 masks |
| M12 | Q4.5 | log-log scatter `avg_weekly_visits*tenure_days/7` vs `total_visits` with y = x, repaired rows in a different colour | cell 23 formula |
| M13 | Q4.7 | scatter `meeting_room_hours` vs `24*tenure_days` with y = x; the 32 removed rows above the line | cell 19 rule |
| M14 | Q4.10 | before/after bars of members breaking each rule (after = 0) | counts of Q3.1 and cell 24 |
| M15 | Q4.12 | bars of missing `lifetime_value` rate by tier and by status | `df.groupby(...)['lifetime_value'].apply(lambda s: s.isna().mean())` |
| M16 | Q5.1, Q5.5 | strip plot of the repeated rows by file position; rug of ids for copies vs others (copies only right of 15,000) | cell 30 masks, `id_num` |
| M17 | Q5.3 | stacked bar 174 vs 171 groups (identical vs different in raw text) | cell 30 |
| M18 | Q8.1 | histogram + boxplot of the 7 variables not drawn; one skewed variable with mean and median lines | `metric_features[7:]` |
| M19 | Q8.2 | bars of skew sorted, dashed line at 1; dot pairs median vs mean on a log axis | table of cell 38 |
| M20 | Q8.3 | log-axis strip of `lifetime_value` coloured by tier with lines at the 99th percentile (26,122), 100,000, 1,000,000 | clean table |
| M21 | Q8.4 | horizontal bars of add-on usage with a line at 5% | `df[flag_features].mean()*100` |
| M22 | Q9.2 | two scatters of `tenure_days` vs `lifetime_value`: raw (Pearson 0.13) and ranks (Spearman 0.93) | `rank(pct=True)` of both |
| M23 | Q9.4 | one panel of active share by tier with labels | `pd.crosstab(tier, is_active, normalize='index')` |
| M24 | Q9.5 | median and 25-75% range of visits and of value by tier (value climbs, visits do not) | `groupby('plan_tier_clean')` |
| M25 | Q9.6 | histogram of `recency_days` for active members, log y, line at 180 days (847 members) | clean table |
| M26 | Q10.2 | histogram of `utilization_ratio`; grouped bars by tier and status from the table of cell 52 | `actual / entitled` |
| M27 | Q10.4 | `total_visits` vs `lifetime_value` with lines of constant value per visit (10, 100, 1,000) | clean table |
| M28 | Q10.5 | histogram of `rfm_score` coloured by tier (are the two humps tiers?) | analysis-ready CSV |
| M29 | Q11.1 | clustered heatmap of `1 - abs(rho)` for `num_cols` | `df[num_cols].rank().corr()` |
| M30 | Q12.1 | 100% stacked bars of distance shares, raw vs z-score | `distance_share` of cell 58 |
| M31 | Q12.2 | three histograms of `lifetime_value`: raw, z-scored, signed-log then z-scored | cells 58, 61 |
| M32 | Q12.3 | line chart of std/mean vs number of variables, plus a line for noise columns added to 2 real variables | cell 61 with `rng.normal` columns |
| M33 | Q13.1, Q13.2 | scatter `knn_score` vs `iso_score` with 1% lines and the 24 "both"; PCA map coloured by tier | cell 64 |
| M34 | Q13.3 | grouped bars flagged vs not flagged: data-quality flag share (20.4 vs 2.4) and top-1% value share (15.4 vs 0.5) | cell 65 |
| M35 | Q14.1 | UpSet-style chart of the five hypothesis masks, plus the 35% with none | `groups` dict of cell 68 |
| M36 | Q14.2 to Q14.6 | H1: hexbin value vs tenure with region shaded; H2: scatter recency vs utilization for active premium members with the box; H3 vs H1 tenure strip; H4 tenure histogram of ended hot_desk and flex with a line at 180; H5 median value by `addon_breadth` | `groups` masks on the analysis-ready CSV |

## Concepts and where to find them

| concept | entries |
|---|---|
| placeholder or sentinel (999, 1970-01-01, lifetime_value 0, n_colleagues -1) | Q2.8, Q3.4, Q3.5, Q4.6, Q4.9 |
| NaN vs NaT, `.loc`, masks, `duplicated(keep=...)` | Q2.2, Q2.7, Q3.1, Q4.3, Q5.1 |
| `tenure_days`, `snapshot_date`, `expected_recency` | Q2.8, Q3.2, Q3.3, Q4.2 |
| plan length vs tier | Q3.7, Q4.4 |
| impossible values | Q3.1, Q3.8 |
| duplicates (16 repeated ids, 340 copies, 15,465 -> 15,109) | Q5.1 to Q5.6 |
| skew, median vs mean | Q8.2, Q9.2 |
| scaling, z-score, 88% vs 15% | Q12.1, Q12.2 |
| outliers (IQR, k-NN, Isolation Forest) | Q8.2, Q8.3, Q13.1 to Q13.4 |
| utilization, RFM | Q10.2, Q10.5 |
| hypotheses H1 to H5 | Q14.1 to Q14.7 |
| link to Deliverable 2 | Q6.1, Q15.1, Q15.2 |

## Open points (short list; full detail in `16_open_points.md`)
1. `tenure_days` set to missing for 149 wrong members by cell 50 (297 missing instead of 148).
2. `recency_days` text says extract date minus last swipe, code uses the end date for ended members.
3. `total_visits` repair (ratio estimate, 151 rows) is not in the decision table and its validation is not shown.
4. Negative `lifetime_value` and negative `total_visits` are on the same rows (31 of 82 and 31 of 42); the "refund" argument rests on visits computed before the repair.
5. Sign-flip test is not matched on visits; result inconclusive.
6. "16 repeated ids" is 15 plus one special case (`CW015101`).
7. Several checks are true by construction.
8. 24-hours-a-day limit is very loose (max 12,372 meeting hours remains).
9. 46 members above 100,000 in `lifetime_value` (17 above 1,000,000) were not inspected one by one.
10. Some claims have no output (colleagues rule, flag False means 0 hours, 81 negatives, age group 1 to 9 includes one 14).
11. Histogram grid shows 7 of 14 variables.
12. The 63% mixes outliers and missing values (51% outliers, 25.7% any missing).
13. Curse-of-dimensionality table mixes dimension with variable choice.
14. PCA map shows several blobs; text says no island.
15. Hypothesis profile cells partly restate the rules.
16. RFM bimodality and the tenure spike at 1,095 are not explained.
17. The distance share is 88% in the saved output (not 89%).
18. Small wording slips (637 vs 638).
19. Paragraphs marked "first reading, for the group to rewrite" must be rewritten and AI help disclosed.
