# Defense: theory and "why did you choose X" questions

How to use this: for every decision the instructors can ask "why X and not Y?". Each answer has the same shape: **what we did, why, what the opposite would be good for, and how we checked.** That is also the rule in the notebook (every decision needs evidence, a reason and a check). If you cannot recall a number, say where it lives in the notebook and open it.

Honest note to keep in mind: in Deliverable 1 we did **not** impute missing values. We left them missing and flagged them (notebook section 4, "Decisions 4 to 8"; section 5 table). So when asked "mean or median?", the true answer is in 1.1. Do not claim we imputed.

---

## 1. Missing values and imputation

### 1.1 Why median and not mean? (and the opposite)
- **What we did:** we describe skewed variables with the median, and the only fill-in in D1 is a median fill used for one demonstration in section 11 (share of squared distance per feature). The real imputation is a Deliverable 2 decision, where we plan to compare median against nearest neighbours.
- **Why median:** most visit, add-on and value variables are strongly right-skewed (section 7: median far below mean, e.g. `meeting_room_hours` median 0 and mean 33). The mean is dragged towards the long tail and by the few extreme members, so filling gaps with it would invent a "typical" member who is richer than most real ones. The median is not pulled by extremes. (Lab 06 shows this with injected outliers.)
- **When the mean is better:** a roughly symmetric variable without outliers, where the mean uses all information and has lower variance. The mean also keeps the total, which matters if you later sum values.
- **Mode** for categoricals, because a mean of categories has no meaning.
- **Weakness of both (say it before they do):** a single value for all gaps shrinks the variance and weakens correlations, and it ignores that a missing `lifetime_value` may depend on tier or tenure. That is why we want to compare against KNN imputation.

### 1.2 Why did you not impute in D1?
- Imputation depends on the model and on the algorithm (distance-based or not), and doing it before scaling or before choosing the views would leak a guess into every later step. We also wanted a before/after comparison later.
- We still repaired what has an exact rule (e.g. `total_visits` = weekly average x days / 7, validated: within 10% for 93% of sound rows, flagged `visits_repaired`).
- **Opposite choice:** impute early if a teammate needs a complete table for exploration. We then would keep the missing-flag so the guess stays visible.

### 1.3 Why is a 0 or 999 "missing" and not a real value?
- Evidence first: members with `lifetime_value` = 0 look like ordinary paying members (similar tenure, visits, renewals), so 0 is a placeholder. 999 days since last visit disagrees with the swipe dates. 1970-01-01 is the computer zero date; those members' last swipes are a median 19 days before the extract against 351 for members who really ended.
- Keeping them would let distance treat a missing value as a real, extreme member.
- **Opposite would be right if:** zero-value members were free trials or comps. We say this in the notebook and would ask ACDC.

### 1.4 MCAR, MAR, MNAR: what is your mechanism?
- MCAR: missing at random, unrelated to anything. MAR: related to other observed variables. MNAR: related to the missing value itself.
- 18% of `lifetime_value` is unknown. Most of it comes from placeholders, which tie it to how the record was produced, so we should not assume MCAR. Section 5 says we checked the mechanism. If gaps depend on tier or tenure (MAR), median per tier or KNN is better than one global median. If they depend on the value itself (MNAR, e.g. zero stored for unknown), no imputation fully fixes it, which is why we flag.

### 1.5 KNN imputation: how and why compare it?
- Fills a gap from the k nearest rows by distance (Lab 01 link), so it uses the other variables. It only works on numeric columns and needs scaling first, otherwise the large-range variable decides who is "near". It is slower and the result depends on k and the metric.

---

## 2. Outliers

### 2.1 Why did you not remove the outliers?
- The IQR rule flags candidates only (Q1 - 1.5 IQR, Q3 + 1.5 IQR). Our variables are right-skewed, so the rule flags a large share of ordinary values. Applied to every feature at once it removes far more than the 5% rule of thumb.
- The top 1% by `lifetime_value` (151 members) are long-tenured (median 927 days vs 280) and 43% are private office: real, most valuable members. Removing them deletes the people we most want to find.
- **Rule we state:** when extremes are the important rare cases, do not remove them: transform or cap.
- **Opposite would be right if:** the value is impossible (negative count, hours above physical limit, age 149). Those we set to missing, because they are errors, not extremes.

### 2.2 Remove vs cap (winsorize) vs transform vs keep?
- **Remove:** loses rows and information; only for proven errors.
- **Cap (winsorize):** keeps the row and limits its pull on distance. Good when the order matters but the size does not.
- **Transform (log):** compresses the tail but keeps order and the relative differences. Needs care with zeros and negatives: 81 `lifetime_value` are negative, so a plain log fails and we need a signed log or a shift.
- **Keep:** fine for tree-based or density methods, not for k-means (squared distance, mean-based).
- Our plan for D2: transform or cap, then also run without the 46 extreme members and compare.

### 2.3 The 46 members above 100,000: why keep and flag?
- Two readings fit: real large accounts, or values in the wrong unit (about 93% would fall inside their tier's range if divided by 100, but dividing by 1,000 also fits, so this does not settle it). The file cannot tell, so we flag (`value_extreme`) and ask ACDC. Deleting would be a guess; silently keeping would be a guess; flagging keeps both options open.

### 2.4 Multivariate outliers (bonus): why two methods?
- A member can be normal on every single variable and strange in the combination, so univariate boxplots miss them. We used k-NN distance and Isolation Forest, which find different kinds of oddness, and look at the overlap (280 flagged, 24 by both).
- Isolation Forest isolates points by random splits; anomalies need fewer splits. k-NN distance asks how far a point is from its neighbours.
- **Caution:** Isolation Forest is probably not from the course labs, so be ready to say we added it for the bonus and explain it as above.
- 15.7% of the flagged are in the top 1% by value and 20.7% carry a data-quality flag: some are errors, some are our best members. So we do not delete.

---

## 3. Scaling and transformation

### 3.1 Why scale at all?
- Euclidean distance adds squared differences, so the feature with the biggest range decides. We measured it: in raw units `lifetime_value` alone makes up 89% of the squared distance between two random members; after z-scores the largest share is 15% (section 11). Without scaling, any clustering would just be a value split.

### 3.2 Standardisation (z-score) vs min-max?
- **Z-score:** mean 0, standard deviation 1. Good default for k-means and PCA-style methods; not squeezed by one outlier as badly as min-max.
- **Min-max:** bounded 0 to 1. Useful when you need a fixed range, but one extreme value squashes everyone else into a tiny interval, which is exactly our situation (long tails).
- **Skew survives scaling:** z-scoring fixes units, not the tail. So the order in D2 is transform (log or cap), then scale.
- **Rank scaling in the RFM score:** we used it on purpose because value and visits are heavily right-skewed and a rank is not pulled by extremes.

### 3.3 Why log?
- Compresses right tails so that big differences at the top do not dominate. Cost: harder to interpret (we convert back for profiling), and zero/negative values need handling.

---

## 4. Correlation and feature selection

### 4.1 Pearson vs Spearman?
- Pearson measures linear association and is sensitive to extremes. Spearman is Pearson on ranks: it measures any monotonic relation and is robust.
- Our evidence: tenure vs value is 0.93 by Spearman but only 0.13 by Pearson, because a few huge values flatten it. Also Lab 04: r can be about 0 while a clear non-linear pattern exists, so always plot.
- Correlation is not causation: value follows tenure, but it does not mean tenure causes value.

### 4.2 Why drop `entitled_visits_last_period` or `plan_days_per_week`?
- They correlate at 0.91 because the plan sets the entitlement. Two variables carrying the same information count twice in the distance, so that dimension gets double weight. Rule used in the labs: look at |r| above 0.9 and drop one.
- We kept `utilization_ratio` and `recency_days` although they correlate at -0.70, because they measure different things (use of the plan vs how long ago). The threshold is a rule of thumb, not a law.

### 4.3 Relevancy: why leave out country, gender, age?
- Section 10: gender and account type explain nothing; country and industry explain about 4% of the spread in value; age vs value is 0.01. Irrelevant variables add noise to the distance. We use them afterwards to **describe** the clusters, not to form them.
- **Opposite choice:** include them if the business wants demographic segments, or if D2 shows they separate clusters.

### 4.4 Why a few variables per view and three views?
- Curse of dimensionality: distances blur as variables grow (the spread of distances fell from 0.6 with 2 variables to 0.3 with 8). Splitting into value, behaviour and lifecycle keeps each view small and interpretable, then we merge.

### 4.5 Metric vs non-metric variables
- Metric: numeric measurements where distance makes sense. Non-metric: categories and booleans. Distance on raw category codes would be meaningless (1 is not "close" to 2), so categories need encoding (one-hot) or a different method. Left for D2.

---

## 5. Data cleaning decisions

### 5.1 Duplicates: why drop?
- `member_id` is the entity key. 15 repeats are identical in all columns and at the end of the file (export artefact). 341 more are the same member under a second id: after cleaning they match in dates, age, visits and exact `lifetime_value`; all sit in the block of ids appended after 15,000. This is an inference, not a proof. If ACDC said a member rejoined with a new id, we would reconsider.
- **Opposite:** different values under one id would be a renewal or plan change, so keep.

### 5.2 Why keep the 82 negative lifetime values?
- Compared with members of similar visits and tenure, the negative sizes match positives for short stays and are smaller for long stays; 41% are hot desk and 27% flex. This fits refunds on short memberships, but a sign error is not ruled out. We cannot separate them, so we keep and say so. Our first comparison against all members was misleading (31 of 82 also had a broken `total_visits`); we corrected it.

### 5.3 Why flag instead of fix for dates out of order and extreme visit frequency?
- We cannot tell which of two values is wrong, or whether the date is just the limit of the records. A guess would hide the problem. Only exception: `tenure_days` set to missing where end is before start, since a negative interval has no meaning.

### 5.4 Why parse the two date formats separately?
- On pandas 3, `format="mixed", dayfirst=True` also reads ISO dates day-first (2021-08-01 becomes 2021-01-08), which would corrupt tenure. We compared both parsers as the check.

### 5.5 Why `recency_days` = extract date minus last swipe?
- The reported column had a placeholder (999), negatives and a different meaning for active vs ended members. One definition for everyone is comparable. Recomputed value matches the reported one for most rows (that is the check).

---

## 6. Feature engineering

| Feature | Why | Weakness to admit |
|---|---|---|
| `tenure_days` | lifecycle stage; most tied to value | missing where end < start |
| `utilization_ratio` (actual / entitled visits) | two same-tier members can differ: paying-and-using vs paying-and-absent | depends on the entitlement being right |
| `addon_breadth` | depth of relationship | may only mirror tenure and tier (rank 0.39 with tenure, 0.52 with value) |
| `value_per_visit` | what a visit earns | negative for 81 members, missing for 2,718 (18%), unstable when visits are tiny |
| `rfm_score` | one number from recency, frequency, monetary | missing if any part is missing; rank-based so not tied to the euro scale; equal weights are a choice |

Why `is_active` means "has no end date", not "engaged": no end date does not prove payment or use, and the file has no payment history.

---

## 7. Clustering theory (D2 questions they may ask now)

### 7.1 Why at least two algorithms per view?
- Different assumptions: k-means wants round, similar-size clusters and uses means (sensitive to outliers); hierarchical clustering gives a tree and needs no k up front; density methods (DBSCAN) find odd shapes and mark noise; Gaussian mixtures allow different spreads and soft membership. If two algorithms agree, the structure is more believable.

### 7.2 How do you choose k? Why "4 to 6"?
- The 4 to 6 is a hypothesis from reasoning, not a result: four patterns plus a middle group (35% fit none of the rules), and each of the three views supports about three levels, so merging gives five or six.
- In D2 we will test it with methods from the course (check which ones the labs cover before naming silhouette, elbow or dendrogram). Also check that the clusters are stable and interpretable and useful for the business, not only that a score is high.

### 7.3 Why not use the hypothesis groups directly (rule-based)?
- The rules are our guesses from simple thresholds; groups overlap and 35% fit none. Clustering finds structure from all variables together, and we use the hypotheses as a check: if clustering recovers something like them, that is evidence; if not, we are wrong, and each hypothesis lists "we are wrong if".

### 7.4 What is unsupervised learning here, and how do you know a segmentation is good?
- No target variable. Quality = internal (compact, separated), stability (similar under resampling or another algorithm), and business use (distinct profiles that ACDC can act on). A good score with clusters nobody can describe is not good.

---

## 8. Process questions

### 8.1 CRISP-DM: where are you?
- Business understanding, data understanding, first part of data preparation (repairs that need no guessing, plus feature construction). Modeling, evaluation, deployment are D2 and beyond. It is iterative: D2 findings may send us back to cleaning.

### 8.2 Why keep an untouched baseline copy?
- To compare before and after for every step (counts, share of data kept) and to prove each fix did what we claimed.

### 8.3 Why the claim "paying but absent" is only a hypothesis?
- It rests on "no end date means still paying". No payment history exists, so ACDC must confirm.

### 8.4 What would change your mind?
- Each hypothesis has a "we are wrong if" column (section 12). Example: H2 fails if clustering puts those members with the engaged ones, or no end date turns out to mean they stopped paying.

### 8.5 Limits of the whole analysis
- One snapshot (no time series), no payment data, units of `lifetime_value` uncertain for the extremes, 18% of value unknown, and several decisions are inference (duplicates under another id, negative values).

---

## 9. AI-use questions

- "Did you understand the code?" Be able to open any cell and say what it does, what the input and output are, and why the step is there. If you cannot, say so and read it; do not bluff.
- "What was your contribution?" Choosing the questions, the checks and decisions to keep, reading the outputs, rejecting what looked wrong (e.g. the first negative-value comparison was corrected, and the `tenure_days` stale-mask bug was fixed), and the interpretation (premium members who pay but do not come).
- Never claim you wrote what Claude Code wrote. The disclosure on the cover is accurate.

---

## 10. Quick drill: say each in one sentence

1. Median because the data are right-skewed and the mean is pulled by the tail.
2. We did not impute in D1 because it depends on the model; we flagged instead.
3. We keep extremes because they may be our most valuable members; we cap or transform, we remove only impossible values.
4. We scale because distance is dominated by the largest range (89% by `lifetime_value`).
5. Spearman because Pearson is flattened by a few huge values (0.13 vs 0.93).
6. We drop one of two variables with |r| above 0.9 because they count the same information twice.
7. We flag rather than fix when the data cannot tell which value is wrong.
8. Two algorithms per view because each has different assumptions and agreement is evidence.
9. 4 to 6 clusters is a hypothesis to be tested, not a result.
10. "No end date" is not proof of payment.
