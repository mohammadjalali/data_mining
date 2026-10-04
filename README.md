# ACDC Member Segmentation (Group 01)

Data mining project for the course assignment in `guide.md`: segment the members of a coworking space (ACDC)
with unsupervised learning, following CRISP-DM.

| Deliverable | Files to hand in | Due | Status |
|---|---|---|---|
| 1. EDA (20 pts) | `Group01_EDA_Code.ipynb`, `Group01_EDA_Slides.pdf` | 4 Nov 2026 | Notebook written (two bonuses done); slides not started |
| 2. Clustering (60 pts) | `Group01_Clustering_Code.ipynb`, `Group01_Clustering_Report.pdf` | 3 Jan 2027 | Not started (report skeleton in `report/`) |
| 3. Discussion (20 pts) | Individual in-person assessment | Jan 2027 | Nothing to produce |

## Set up

You need [uv](https://docs.astral.sh/uv/) (it also installs the right Python, 3.12). From the project folder:

```bash
uv sync                    # creates .venv with pandas 3, matplotlib, seaborn, jupyterlab, streamlit, plotly
uv run jupyter lab         # open notebooks/Group01_EDA_Code.ipynb
```

Always run the notebook with this environment. The code relies on pandas 3 behaviour; for example,
`pd.to_datetime(format="mixed", dayfirst=True)` swaps day and month on ISO dates there, which the notebook works around.

The notebook reads `data/acdc_members.csv` (the assignment dataset, semicolon-delimited). Put it there if it is missing.

## Project layout

```
guide.md                      the assignment (read first)
notebooks/                    Group01_EDA_Code.ipynb (Deliverable 1); the clustering notebook goes here too
data/
  acdc_members.csv            raw dataset from the course
  external_eurostat_remote_work.csv   external data for the D1 bonus (section 6)
  acdc_members_analysis_ready.csv     written by notebook section 8, read by the dashboard
dashboard/app.py              interactive dashboard, D1 bonus (screenshots in dashboard/screenshots/)
report/                       LaTeX report for Deliverable 2 (main.tex + sections/)
scripts/                      fetch_eurostat.py, make_submission.py, check_types.py
docs/EDA_WALKTHROUGH.md       plain-English explanation of every notebook section
PLAN.md, NEXT_STEPS.md        full checklist and current status
```

## Run the notebook

Open `notebooks/Group01_EDA_Code.ipynb` in JupyterLab and use **Kernel > Restart Kernel and Run All Cells**. It takes
under a minute. Sections: 1 business understanding, 2 loading, 3 data quality (scan, standardise, checks,
decision log, apply the decisions), 4 descriptive statistics, 5 feature engineering, 6 external data bonus,
7 synthesis, 8 dashboard bonus. The last cell writes `data/acdc_members_analysis_ready.csv`.

To run it from the command line instead:

```bash
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/Group01_EDA_Code.ipynb
```

## Type checking

The notebook's functions are fully annotated, and a type checker (mypy with pandas-stubs, both dev dependencies)
keeps it honest:

```bash
uv run python scripts/check_types.py        # checks the notebook, dashboard/app.py and scripts/
```

The script joins the notebook's code cells, runs mypy, and reports each error with its notebook cell and line
(for example `code cell 8, line 24`). It must print `No type errors.`; run it after editing code. The rules are in
`[tool.mypy]` in `pyproject.toml`: every function needs parameter and return types. For code you add to the
notebook: annotate functions (use `def` instead of `lambda` for helpers you name), and prefer `float(...)` or
`.to_numpy(dtype=float)` where the pandas stubs return a broad scalar type.

## Dashboard (D1 bonus)

```bash
uv run streamlit run dashboard/app.py      # opens http://localhost:8501
```

Run the notebook first if `data/acdc_members_analysis_ready.csv` does not exist. The dashboard has sidebar filters,
key figures, a distribution explorer, a two-way heat map, a scatter explorer, and a drill-down list with CSV download.

## External data (D1 bonus)

`data/external_eurostat_remote_work.csv` holds Eurostat's "usually working from home" series (table `lfsa_ehomp`).
To rebuild it from the source (needs internet):

```bash
uv run python scripts/fetch_eurostat.py
```

## Report (Deliverable 2)

```bash
cd report && make          # needs a LaTeX installation (pdflatex or latexmk); builds main.pdf
```

The report is limited to 10 pages of content (annexes excluded). The AI Usage Statement, Contribution Statement and
Responsibility Statement in `report/sections/annexes.tex` are mandatory.

## Prepare the submission

```bash
python3 scripts/make_submission.py d1      # Deliverable 1
python3 scripts/make_submission.py d2      # Deliverable 2 (compiles the report first)
```

The script writes to `submission/` (git-ignored):

- the two files to upload, with the exact names the guide requires (`Group01_EDA_Code.ipynb` and `Group01_EDA_Slides.pdf`,
  or `Group01_Clustering_Code.ipynb` and `Group01_Clustering_Report.pdf`);
- `Group01_D1_package.zip` / `Group01_D2_package.zip` with everything needed to re-run the work (notebook, dataset,
  external data, dashboard, `pyproject.toml` and `uv.lock`, this README).

Before building, it checks that the notebook has no error outputs and that every code cell was run, and afterwards
it lists placeholders still in the files (member names, `TODO`, `Placeholder` in the report).
Put the finished slides at `slides/Group01_EDA_Slides.pdf`. Use `--allow-missing` to build before the slides or the
report exist, and `--help` for the other options.

Before you submit, restart the kernel and run all cells once more so the saved outputs match the code.

## Rules to remember (from `guide.md`)

- Name files exactly `GroupXX_...` as above; slides: 3 to 5 content slides excluding the cover.
- Deliverable 2's report needs an AI Usage Statement naming every AI tool used and how; student contribution must
  exceed AI contribution, so the interpretation and recommendations must be the group's own analysis.
- Every decision on the data needs a stated reason backed by evidence (see the decision log, section 3.7 of the notebook).
