# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project state

Deliverable 1 (EDA) is in progress; Deliverable 2 (clustering) has not started. The repository contains:

- `guide.md`: the assignment specification (read it before doing any work).
- `data/acdc_members.csv`: the member-level dataset (semicolon-delimited).
- `notebooks/Group37_EDA_Code.ipynb`: the Deliverable 1 hand-in notebook (Group 37): EDA, data quality, engineered features, variable relevance, hypotheses and the link to Deliverable 2. It is generated and run from a builder script kept outside the repo, so edit the notebook directly from now on. `notebooks/Group37_EDA_Bonus.ipynb` holds the two optional bonuses (multidimensional outliers, dashboard); it starts from `data/acdc_members_analysis_ready.csv`, which the last cell of the main notebook writes, so run the main notebook first. `notebooks/Group01_EDA_Code.ipynb` is the earlier, longer version (it also holds the Eurostat and dashboard bonuses and feeds the slide figures); it is no longer the hand-in.
- `notebooks/Group01_EDA_Code.ipynb`: (older) Deliverable 1 notebook. Sections 2 and 3 (loading, data quality) are
  done and evidence-backed, including a decision log (3.7) and the repairs applied in 3.8. Sections 1, 4, 5, 6
  and 7 are written as AI-assisted drafts from the real numbers; the group must still rewrite them in its own
  words and list the AI help in the AI Usage Statement. It runs top to bottom with no errors.
- `data/external_eurostat_remote_work.csv`: Eurostat remote-work series used by the Deliverable 1 bonus (section 6).
- `dashboard/app.py`: the Deliverable 1 interactive dashboard bonus (Streamlit + Plotly, section 8 of the notebook).
  Run `uv run streamlit run dashboard/app.py`; it reads `data/acdc_members_analysis_ready.csv`, which the notebook
  writes. Screenshots are in `dashboard/screenshots/`.
- `PLAN.md` (full checklist), `NEXT_STEPS.md` (rolling status), `docs/EDA_WALKTHROUGH.md` (plain-English
  explanation of each notebook section).
- `report/`: a LaTeX skeleton for the Deliverable 2 report (has a `Makefile`).

The Python environment is managed with `uv` (`pyproject.toml` + `uv.lock`): run `uv sync`, then
`uv run jupyter lab`. Always run the notebook in this project environment (pandas 3.x). Some pandas behaviour
differs from pandas 2, for example `pd.to_datetime(format="mixed", dayfirst=True)` swaps day and month on ISO
dates. There is no test or lint tooling, but the code is type-checked: every function in the notebook, dashboard and
scripts is annotated, and `uv run python scripts/check_types.py` (mypy + pandas-stubs, settings in `[tool.mypy]`)
must report no errors. Annotate new functions and re-run it after editing code.

## What this project is

Consulting-style data mining project: segment Amazing Creative Desk Coworking (ACDC) members using
unsupervised learning, from multiple perspectives (value-based, behavioral, others), following CRISP-DM.
Full requirements, grading, and dataset schema are in `guide.md` — read it before doing any work here.

## Deliverable structure (see guide.md for full detail)

- **Deliverable 1 — EDA**: `GroupXX_EDA_Code.ipynb` + `GroupXX_EDA_Slides.pdf` (max 5 content slides).
- **Deliverable 2 — Clustering**: `GroupXX_Clustering_Code.ipynb` + `GroupXX_Clustering_Report.pdf`
  (max 10 content pages, template-based). Must apply ≥2 clustering algorithms per perspective and merge
  perspectives into one final segmentation.
- **Deliverable 3 — Discussion**: in-person individual assessment, no artifact to produce.

File naming (`GroupXX_...`) must be followed exactly as specified.

## Hard constraints to respect when producing any deliverable content

- **AI usage must be disclosed.** Deliverable 2's report requires a mandatory "AI Usage Statement" annex
  naming which AI tools were used and how (ideation, code assistance, refining, proofreading) — or stating
  explicitly that none were used. This annex, plus a Contribution Statement and Responsibility Statement,
  do not count toward the page limit.
- **Student contribution must exceed AI contribution.** Do not just generate final insights, business
  interpretations, or strategic recommendations wholesale — those must be the group's own analysis. AI
  assistance should read as assistance (code scaffolding, drafting help, proofreading), not as the
  substance of the interpretive/strategic content.
- Notebooks must execute cleanly top-to-bottom in a fresh environment with all outputs visible.
- Report is a hard **10-page maximum** (content only, excluding annexes); slides are **3–5 content slides**
  (excluding cover).

## Notebooks in git

Committed notebooks have no outputs, execution counts or machine-specific metadata: a git clean filter
(`scripts/clean_notebook.py`, set up per clone with `python3 scripts/setup_git.py`) strips them on `git add`, and the
working copy keeps its outputs. This avoids merge conflicts. Do not bypass the filter or commit an executed copy by hand. `data/acdc_members_analysis_ready.csv` is a generated notebook output and is
git-ignored. Hand-in files are produced with `uv run python scripts/make_submission.py d1 --execute`. A GitHub Action
(`.github/workflows/notebook.yml`) runs the notebook on every push, checks types and notebook cleanliness, and uploads an HTML
export; keep it green.

## Every data decision needs a reason backed by evidence

Never apply a cleaning step, filter, or transformation just because it is conventional. For anything we
do to the data (drop, impute, cap, merge categories, recode, transform), the notebook must show:

1. **The evidence that exposed the problem**: the check, count, or chart that found it, not a hard-coded
   fix with no trace of how we knew. Prefer a systematic scan (type check, value list, sentinel scan,
   cross-field rule) over "we noticed it".
2. **The reason for the chosen action**: why this action and not another, and what it does to the
   clustering. Say what could justify the opposite choice.
3. **A check that the fix did what we claimed**: e.g. 0 labels left untranslated, counts before vs after.

Do not assume that "odd" means "wrong". Examples from this project:
- A repeated `member_id` could be a legitimate second record (a renewal, a re-joined member, a plan
  change), not an error. We dropped the 15 repeats only because they are identical in every column and
  all sit at the end of the file (export artifact). Different values would have meant keeping them or
  investigating.
- Fully duplicated rows are not automatically errors either: identical rows can be genuine if the data
  has no unique key. Here `member_id` is the entity key, and that is why exact copies are safe to drop.
- Outliers flagged by the IQR rule (e.g. very high `lifetime_value`) can be the most valuable members.
  Inspect before removing.
- A sentinel (1970-01-01, 999) is a placeholder, so convert it deliberately, and state what it means.

If a decision has no stated reason in the notebook, treat it as unfinished. Write the reason and the
justification in the notebook's decision log.

## Dataset schema

See `guide.md` §8.2 ("Annex: Dataset Information") for the full member-level variable dictionary
(demographics, plan/tier, visit/usage metrics, add-on usage flags, `lifetime_value`, etc.) — needed for
feature engineering decisions in both deliverables.
