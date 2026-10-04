# ACDC Segmentation Project — Step-by-Step Plan

Strategy: **Core deliverables executed to full-mark standard + one low-risk bonus per deliverable**
(External Data Integration for D1, Financial Impact Modeling for D2). See `guide.md` for full grading detail.

Deadlines: D1 = 4 Nov 2026, D2 = 3 Jan 2027, D3 = TBA (Jan 2027).

---

## Phase 0 — Setup

- [ ] Confirm group members enrolled on Moodle (max 4, recommended 3).
- [x] Obtain/confirm the dataset (member_id-level table per `guide.md` §8.2). In at `data/acdc_members.csv`.
- [x] Set up shared repo/notebook environment; agree on file naming: `Group01_EDA_Code.ipynb`,
      `Group01_EDA_Slides.pdf`, `Group01_Clustering_Code.ipynb`, `Group01_Clustering_Report.pdf`.
      Repo is git-initialized with a remote (`github.com:mohammadjalali/data_mining`), and the
      Python environment is managed with `uv` (`pyproject.toml` + `uv.lock`) — everyone runs
      `uv sync` then `uv run jupyter lab` to get the identical pandas/numpy/matplotlib/seaborn stack.
- [ ] Assign rough ownership areas per member (for later Contribution Statement) — but review guide
      §6.3: AI can assist, but each person's own analytical contribution must exceed AI's.

---

## Phase 1 — Deliverable 1: EDA (target: 4 Nov 2026)

**Status:** unblocked. The real dataset is in at `data/acdc_members.csv`, `DATA_PATH` in the notebook points
at it, and `notebooks/Group01_EDA_Code.ipynb` runs top-to-bottom with no errors. Section 3 (Data Quality
Issues) follows scan -> standardise -> list what is wrong -> prove -> raw vs standardised -> decision log:
a column-by-column scan with mechanical flags (wrong type, placeholder-like values, colliding spellings,
long tails, missing data) leads to each fix, and every fix shows the evidence that exposed the problem.
Already fixed (formatting only): 15 duplicate member rows (identical, appended at the end of the file);
spelling and casing variants in gender, plan_tier, country and industry; text `lifetime_value`; the mixed
ISO/`DD/MM/YYYY` dates (explicit parsing, because on pandas 3 `format="mixed", dayfirst=True` swaps day and
month on ISO dates and had inflated "end before start" from 152 to 1,319 rows); the `1970-01-01` end-date
placeholder (now `is_active`). Found and documented, with the planned handling and the reason for each in
the decision log (3.7): placeholders `days_since_last_visit` = 999 (1,298) and `n_colleagues_on_account` = -1
(565), `lifetime_value` exactly 0 (1,742, looks like a placeholder), 597 members starting on the first day of
the records (tenure cut off), negative or impossible counts and hours, end before start (152), ages outside
16-100 (143), plan lengths of 0 or 9 days (97), and missing values. 3,478 members (22.5%) break at least one
rule. Section 3.8 then applies the decisions that need no guessing (broken values become missing or are restored
from another column, with flags), so every later section works on an analysis-ready table; statistical
imputation is left for the Deliverable 2 data preparation. Section 5 measures tenure to the extract date
(2024-01-01) instead of to today. Sections 1, 4, 5, 6 and 7 are now written as AI-assisted drafts from the real
numbers (takeaways per variable group, a feature justification table, a variable-relevance analysis, the
Eurostat remote-work bonus with a credibility assessment, and the four-question synthesis with a k-means
preview that suggests 4-6 groups). The group must still read them, rewrite them in its own words, fill in the
member names/IDs in the header, and list the AI help in the AI Usage Statement.

Everything below is scaffolded and owned, but still needs the actual write-up prose swapped in against the
real numbers, and the bonus external data source picked. A first pass at the `report/` LaTeX skeleton for
Deliverable 2 (see §2.5) and a draft (AI-assisted, needs rewrite) of §1.5's synthesis answers already
exist ahead of schedule — see the checkboxes below for where each stands.

### 1.1 Business understanding
- [ ] Restate ACDC's segmentation problem in your own words: what decisions will segments drive
      (marketing, pricing tiers, retention)?
- [ ] List the segmentation perspectives you'll pursue: value-based, behavioral, + at least one more
      (e.g. lifecycle/tenure, plan-tier/product-usage).

### 1.2 Data understanding
- [x] Load data, check shape, types, missingness, duplicates.
- [ ] Descriptive statistics + visualizations per variable group:
  - demographics (age, gender, country, industry, team vs individual)
  - plan/tier (plan_tier, plan_days_per_week, n_colleagues_on_account)
  - engagement (total_visits, avg_weekly_visits, days_since_last_visit, entitled vs actual visits)
  - add-on usage flags (meeting rooms, event space, guest passes, print, mail, phone booths, etc.)
  - financial (lifetime_value, n_renewals)
- [ ] Identify anomalies/outliers and note which variables look most discriminative for clustering.
      (Detection done, see the Phase 1 status note above for the full list; still need the
      "most discriminative" interpretation and a remediation decision per field.)
- [ ] Write up data quality issues (missing values, inconsistent dates, membership_end nulls for
      active members, etc.) and how each could distort clustering if unaddressed.

### 1.3 Feature engineering (this is heavily weighted — justify each feature)
- [ ] Utilization ratio: `actual_visits_last_period / entitled_visits_last_period`.
- [ ] Tenure: `membership_end - membership_start` (or ongoing duration if still active).
- [ ] Recency: `days_since_last_visit`.
- [ ] Add-on breadth: count of `uses_*` flags = 1 (service diversity score).
- [ ] RFM-style composite: recency, frequency (avg_weekly_visits), monetary (lifetime_value).
- [ ] Value-per-visit: `lifetime_value / total_visits`.
- [ ] Document, for each engineered feature, what customer behavior it captures and why it should
      help separate clusters — this is explicitly graded.

### 1.4 Bonus — External Data Integration (drafted: Eurostat `lfsa_ehomp`, saved as `data/external_eurostat_remote_work.csv`; group to review)
Second Deliverable 1 bonus (guide §7.1 option 3, Interactive EDA Dashboard): done as a Streamlit app in
`dashboard/app.py` (run `uv run streamlit run dashboard/app.py`), fed by `data/acdc_members_analysis_ready.csv`,
which section 8 of the notebook writes. It has sidebar filters, key figures, a distribution explorer, a two-way
heat map, a scatter explorer, and a drill-down list with CSV download. Screenshots are in
`dashboard/screenshots/`. Together with the external data bonus this uses both D1 bonus options.
- [ ] Source one relevant external dataset (e.g. coworking/flex-office industry benchmarks, or
      country-level economic/remote-work indicators for the `country` field).
- [ ] Use it to contextualize a finding (e.g. compare ACDC visit frequency to industry benchmark).
- [ ] Add a short credibility assessment of the source (who published it, recency, methodology).
- [ ] Keep this tightly scoped — a section, not a second EDA.

### 1.5 Synthesize findings (map directly to the guide's 4 discussion questions)
- [ ] Most unexpected/insightful finding, and what it implies about likely clusters.
- [ ] Biggest data-quality risks for clustering + mitigation plan.
- [ ] Patterns suggesting natural groupings + anticipated cluster characteristics.
- [ ] Non-technical framing: expected number of clusters, key differentiators, anticipated challenges.

Notebook §7 has a "Draft evidence" cell covering all four questions with real numbers pulled from the
cleaned data, explicitly flagged as AI-assisted and not the final answer. Still needs the group's own
interpretation and rewrite before any of the four boxes above can be checked off.

### 1.6 Deliverables
- [ ] `Group01_EDA_Code.ipynb`: clean, Markdown-sectioned, fully executed, no errors on fresh run.
- [ ] `Group01_EDA_Slides.pdf`: 3–5 content slides (excl. cover), insights-first (not raw charts dump).
- [ ] Submit before scheduled discussion (target window 09–13 Nov 2026, unconfirmed).
- [ ] Rehearse the discussion: be ready to explain methodology and defend feature choices live.

---

## Phase 2 — Deliverable 2: Clustering (target: 3 Jan 2027)

### 2.1 Modeling prep
- [ ] Carry forward validated/engineered features from D1; address D1's flagged data-quality issues.
- [ ] Decide feature sets per perspective (value-based vs behavioral vs the third perspective) —
      don't reuse identical feature sets across perspectives without justification.
- [ ] Scale/transform features appropriately (log-transform skewed monetary/visit fields, standardize).

### 2.2 Clustering per perspective (≥2 algorithms each, compared)
- [ ] Value-based perspective: e.g. K-means vs hierarchical (Ward) on RFM/value features.
- [ ] Behavioral perspective: e.g. K-means vs GMM (or DBSCAN if density-based patterns expected)
      on usage-pattern features (add-on breadth, visit regularity, utilization ratio).
- [ ] Third perspective (pick from EDA insights, e.g. plan-tier/product mix or tenure/lifecycle):
      two more algorithms.
- [ ] For each: determine k via multiple criteria (elbow, silhouette, gap statistic), validate
      stability (e.g. bootstrap resampling or repeated runs), and profile clusters (means/medians
      per feature, size).

### 2.3 Merge into final segmentation
- [ ] Compare cluster assignments across perspectives — look for consistent, cross-validating groups.
- [ ] Propose one integrated segmentation framework (e.g. cross-tab perspectives into a small number
      of named personas), justified by which cross-perspective patterns are most business-relevant.
- [ ] Be explicit about trade-offs/conflicts between perspectives and how you resolved them.

### 2.4 Bonus — Financial Impact Modeling (max 2 pages + supporting code)
- [ ] Per final segment: CLV estimate, ROI projection for a proposed intervention, rough cost-benefit.
- [ ] Simple investment timeline (e.g. expected payback period per segment).
- [ ] Keep this as a tight, clearly-labeled addendum — don't let it bloat the core report.

### 2.5 Report writing (`Group01_Clustering_Report.pdf`, max 10 content pages, use provided template)

LaTeX skeleton already exists at `report/main.tex` (one file per section under `report/sections/`,
builds to `report/main.pdf` via `make` in `report/`). Only the Introduction's "Data Preparation
Decisions" subsection has real content so far (the duplicate-row fix, with a supporting figure); every
other section below is still a placeholder.

- [ ] Executive Summary — segment findings + strategic recs, exec-audience tone.
- [ ] Introduction — connect D1 findings to clustering objectives; document data prep decisions.
- [ ] Methodology — feature selection, algorithm selection, parameter tuning, multi-method comparison.
- [ ] Results & Validation — technical metrics + statistical validation, business interpretation of
      each segment (profiles, behaviors).
- [ ] Strategic Recommendations — per-segment marketing, service customization, loyalty program ideas.
- [ ] Conclusion — integrate technical + business, note limitations, suggest future work.
- [ ] Annexes (mandatory, outside page limit):
  - AI Usage Statement (name each tool used + how — ideation/code/refining/proofreading; explicit
    "none used" if applicable)
  - Contribution Statement (per-member breakdown, see template in `guide.md` §8.1)
  - Responsibility Statement

### 2.6 Deliverables
- [ ] `Group01_Clustering_Code.ipynb`: multiple algorithms implemented, compared, reproducible, clean.
- [ ] `Group01_Clustering_Report.pdf`: ≤10 content pages + annexes, template-conformant.
- [ ] Financial Impact Modeling bonus section, clearly separated.

---

## Phase 3 — Deliverable 3: Discussion (Jan 2027, in person, individual, 20 pts)

- [ ] Each member reviews the full project end-to-end, not just their own section.
- [ ] Prepare to explain: why these features, why these algorithms, why this final segmentation,
      and what you'd do differently with more time/data.
- [ ] Cross-check that each member can independently explain any AI-assisted content (guide explicitly
      allows being asked to demonstrate comprehension of AI-generated material).

---

## Ongoing / cross-cutting checklist

- [ ] Keep a running log of who did what (feeds Contribution Statement) and how AI tools were used
      (feeds AI Usage Statement) — easier to log as you go than reconstruct at the end.
- [ ] Before each submission: run notebooks fresh top-to-bottom to confirm error-free execution.
- [ ] Before each submission: verify file naming exactly matches `Group01_...` convention.
- [ ] Sanity-check page/slide limits before finalizing (Report ≤10 pages content; slides 3–5 content).
