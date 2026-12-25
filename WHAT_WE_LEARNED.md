# What we've learned so far (Labs 01, 03–06)

The course so far follows the first half of CRISP-DM: Data Understanding (Labs 03–05), then Data Preparation (Lab 06). The goal running through it is customer segmentation. Lab 01 is a separate primer on distances.

Based on a read of every cell (code and markdown) in `notebooks_solutions/`. Saved outputs were not inspected.

## Lab 01: Distances, the foundation of clustering
- **Euclidean distance:** d(A,B) = √Σ(aᵢ − bᵢ)². It works in any number of dimensions. You built it three ways:
  - 2D from scratch.
  - 3D from scratch.
  - n-dimensional with NumPy arrays.
- **Distance matrix:**
  - It is an n×n symmetric matrix with a zero diagonal.
  - You built it with a double loop, then with the optimized `scipy.spatial.distance.cdist`.
  - You rendered it as a heatmap for all of Iris.
- **Nearest neighbor:** `np.argsort(row)[1]` skips index 0, which is the point itself at distance 0.
- **Why it matters later:** every distance-based method (clustering, KNN, KNN imputation) assumes the features are on comparable scales. In the height/age/weight example, whichever feature has the biggest numeric range dominates the distance. The notebook doesn't say this explicitly, but it is the reason for the "Is the data normalized?" question at the end of Lab 06.

## Lab 03: Data exploration (pandas)
- **Dataset:** a customer database (`datamining.db`, SQLite) queried with SQL joins into a DataFrame. The columns are:
  - Demographics: `age` (really year of birth), `income`, `gender`, `education`, `status`, `dependents`.
  - RFM behavior: `frq`, `rcn`, `mnt`.
  - Product counts: `clothes`, `kitchen`, `small_appliances`, `toys`, `house_keeping`.
  - Others: `per_net_purchase`, `description`.
- **Inspecting a DataFrame:**
  - `.shape`, `.columns`, `.info()`, `.dtypes`.
  - `.describe()`, with `include="object"` or `"all"`.
  - `.head()`, `.tail()`, `.unique()`.
- **Selecting data:**
  - `df['a']` returns a Series. `df[['a']]` returns a DataFrame.
  - `.loc` selects by label and `.iloc` by position.
  - Boolean masks filter rows. You broke `df['age'] > birthyear` into its steps.
- **Aggregation:** `sum`, `mean` and similar methods with `numeric_only` and `axis=0/1`. Not every operation makes sense. Summing `education` fails, and summing across all numeric columns in a row is meaningless because the units differ.
- **The four quality checks:**
  - **Missing values:** the empty strings `""` were hiding the NaNs. `replace("", np.nan)` then `isna().sum()` exposes them.
  - **Wrong dtypes:** `income` and `dependents` loaded as `object`. You cast `dependents` to the nullable `"boolean"` so NaNs survive.
  - **Duplicates:** `duplicated()` and `drop_duplicates()`. There were none in the real data, so you practiced on a toy cereal DataFrame.
  - **Strange values:** `education` contains `OldSchool`.
- **Metric vs non-metric features:** you split them by role. Numeric measurements are metric. Categories and booleans are non-metric. The split drives which plots and which treatments apply.
- **First plots:**
  - Pyplot style versus object-oriented style (`fig, axes = plt.subplots(...)`).
  - Histograms and boxplots looped across all metric features in a subplot grid.
  - Matplotlib is low-level and fully customizable. Seaborn is high-level.
- **Preprocessing taxonomy:** coherence check, data editing, cleansing, wrangling and reduction.

## Lab 04: Visualizing numeric variables
- **Univariate:**
  - Histograms: bin count changes the story, which a synthetic example demonstrated.
  - Boxplots: whiskers end at Q1 − 1.5·IQR and Q3 + 1.5·IQR, and points beyond are potential outliers.
- **Design:**
  - Remove chart junk and raise data-ink.
  - `sns.set_style` (darkgrid, white, ticks, whitegrid) and `set_context` (paper, notebook, talk, poster).
  - Seaborn styling also affects plain matplotlib plots.
- **Bivariate, from raw to summarized:**
  - Scatter plots overplot on dense data. Edge colors and `alpha` help.
  - Hexbin bins the data into hexagons and colors by count. A better `cmap` improves it.
  - 2D KDE shows smoothed contours.
  - Jointplot adds marginal histograms.
  - Pairplot shows every scatter in one figure, with histograms on the diagonal.
- **Correlation heatmap:** you improved it step by step:
  - Round to 2 decimals.
  - Annotate only |r| ≥ 0.5, using `np.where` with `np.full(..., "")` and `fmt=""`.
  - Fix the scale with `vmin=-1, vmax=1, center=0`.
  - Use a diverging colormap and square cells.
  - The lower triangle only (homework).
- **Key caveat:** Pearson correlation only captures linear relationships. `age` vs `small_appliances` has about zero correlation, yet the hexbin shows a visible relationship. Always plot the data and don't trust r alone.
- **Reading plots:** you looked for bivariate outliers and unusual density patterns.

## Lab 05: Visualizing categorical variables
- **Univariate:**
  - `countplot` for frequencies.
  - Sort bars automatically with `order=df[col].value_counts().index`.
  - Loop over all categoricals in a subplot grid.
  - Look for low-frequency categories and high cardinality.
- **Missing values in plots:** NaNs break plotting. You made a copy `df_deps` with `dependents` cast to string, and checked what percentage of rows were missing.
- **Categorical vs categorical:**
  - `pd.crosstab` for contingency tables.
  - `groupby([a, b]).size().unstack()` as an equivalent route.
  - Stacked bars.
  - **Absolute vs relative:** `crosstab(..., normalize='index')` gives proportions. Absolute counts mislead when group sizes differ, so judge association from the proportions.
- **Numeric vs categorical:** you added a categorical `hue` to numeric plots to look for group differences. These were histograms, scatter plots, 2D KDE, and pairplot with `hue='dependents'`.
- **Plot choice by number of variables:** 2 variables uses histograms or boxplots per category. 3 variables uses scatter, hexbin or density colored by category.
- **ydata-profiling:** it automates EDA reports and flags correlations and alerts. It is a starting point, not a replacement for your own analysis.

## Lab 06: Data preprocessing
- **Make a copy first.** `df_original = df.copy()` gives you a baseline for before/after comparisons and for the percentage of data kept.
- **Missing data:**
  - The mechanisms are MCAR, MAR and MNAR. The right method depends on why the data is missing.
  - **Mean vs median:** the mean is dragged by skew and outliers, and a demo with injected extreme values showed this. The median is more robust.
  - **Mode** for categoricals.
  - **`KNNImputer`:** it works only on numeric columns and fills a gap from the k nearest rows by distance. That connects back to Lab 01. The notebook toy table asks you to work this out by hand with 2 neighbors and Manhattan distance.
  - **Decision:** the notebook keeps median/mode imputation (`df = df_central.copy()`). KNN can't handle categoricals, and the median is simpler.
- **Outliers:**
  - **IQR rule:** a row survives only if every feature is within bounds, computed with `.quantile()` and `.between(..., inclusive='neither')`.
  - **Cost:** applied to every feature at once, it can discard a lot of rows. The rule of thumb is not to remove more than about 5% of rows, and it's only a rule of thumb.
  - **Manual thresholds:** you set limits per feature from the boxplots, such as `house_keeping <= 40`. This is subjective but lets you use domain judgment.
  - **Combining filters:** you tried `iqr | manual`, then chose the manual version for the dataset.
  - **Winsorizing:** instead of dropping rows, cap values. `rcn > 100` becomes 100, which keeps the row.
  - You checked the result with before/after boxplots in nested subfigures.
- **Feature engineering:**
  - `age` was really birth year, so it was renamed `YoB`.
  - A true `age = 2025 − YoB` was created.
  - `spent_online = mnt × per_net_purchase / 100` was created.
- **Feature selection:**
  - **Redundancy:** a correlation heatmap annotated only above |0.9| shows which features carry the same information. `age`, `mnt` and `YoB` were removed from `metric_features`.
  - **Relevancy:** keep variables that matter for the task. It is left light because no task is defined yet.
  - The columns stay in the DataFrame because they may be useful later for cluster profiling.
- **Iterate:** after preprocessing, redo the exploration. Preprocessing is not one-pass.

## The through-line
1. Load the data and check its types, shape and summary stats.
2. Surface hidden problems: fake blanks, wrong dtypes, duplicates, weird categories.
3. Visualize each variable alone, then in pairs, then by group.
4. Treat the problems: impute, remove or cap outliers, engineer features, drop redundancy.
5. Re-explore, and repeat.
6. Distances (Lab 01) sit underneath all of it, because the clustering that comes next is distance-based.

## Things to watch in the notebooks
These are small inconsistencies that could trip you up:
- **Reference year:** Lab 03 uses 2026 for the age filter, but Lab 06 uses 2025 for `age`.
- **KNN settings:** the Lab 06 markdown describes 2 neighbors with Manhattan distance, but the code uses `n_neighbors=5` with the default metric.
- **Combined outlier filter:** the cell says "more robust/consistent", but `|` (OR) keeps a row if either method accepts it. That is more permissive, not more robust. An AND (`&`) would be stricter.
- **Run-once cells:** the cells that append to or remove from `metric_features` break if run twice.
- **Notebook gaps:** Lab 02 isn't in the folder, and some exercises, such as the boxplots-by-category homework and the Lab 03 ACDC dataset exercise, are left open.
- **Not yet covered:** scaling or normalization, encoding categoricals, and any clustering. The Lab 06 prompt "Is the data normalized?" suggests scaling is next.
