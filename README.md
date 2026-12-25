# ACDC Member Segmentation (Group 37)

[![Demo of the 3D cluster view and the interactive dendrogram](docs/media/demo.gif)](https://mohammadjalali.github.io/data_mining/)

**Try it:** [3D cluster view](https://mohammadjalali.github.io/data_mining/clusters.html) ·
[Interactive dendrogram](https://mohammadjalali.github.io/data_mining/dendrogram.html) ·
[Full demo video (3 minutes)](docs/media/demo.mp4)

Data mining project for the course assignment in `guide.md`: segment the members of a coworking space (ACDC)
with unsupervised learning, following CRISP-DM.

| Deliverable | Files to hand in | Due | Status |
|---|---|---|---|
| 1. EDA (20 pts) | `Group37_EDA_Code.ipynb`, `Group37_EDA_Slides.pdf` | 4 Nov 2026 | Notebook written (two bonuses done); slides drafted in `slides/` |
| 2. Clustering (60 pts) | `Group37_Clustering_Code.ipynb`, `Group37_Clustering_Report.pdf` | 3 Jan 2027 | Four notebooks in `notebooks/Group37_Clustering_Code/`, report in `report/`, bonus pages in `interactive/`; being revised |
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

## Git setup (once per clone)

Notebooks cause merge conflicts because Jupyter saves outputs, run times and your machine's kernel name into the file.
This project keeps all of that out of git, so two people can edit and re-run the notebook and merge without conflicts.
After cloning, run once:

```bash
python3 scripts/setup_git.py          # on Windows: python scripts/setup_git.py
```

What it does: when you `git add` a notebook, git first removes its outputs, execution counts and machine-specific
metadata (`scripts/clean_notebook.py`, wired up by `.gitattributes`). Your own copy is not touched: it keeps its outputs,
and `git status` and `git diff` ignore them. Merges also ignore them (`merge.renormalize`). The settings live in your
clone's `.git/config`, so every teammate has to run the script once; `python3 scripts/setup_git.py --check` verifies it.

What this means in practice:

- A notebook you pull has **no outputs**. Run it (Kernel > Restart Kernel and Run All Cells) when you need to see them.
- The only conflict you can still get is a real one: two people changed **the same cell**. Git then shows just that
  cell's lines between `<<<<<<<` and `>>>>>>>`; keep the version you want, delete the markers, `git add`, commit.
- If JupyterLab says the file changed on disk, choose Reload (do not overwrite after you pulled).
- `data/acdc_members_analysis_ready.csv` is a notebook output, so it is git-ignored. Run the notebook to create it.
- The hand-in needs executed notebooks: `scripts/make_submission.py --execute` runs them for you (see below).

## Project layout

```
guide.md                      the assignment (read first)
notebooks/                    Group01_EDA_Code.ipynb (Deliverable 1); the clustering notebook goes here too
data/
  acdc_members.csv            raw dataset from the course
  external_eurostat_remote_work.csv   external data for the D1 bonus (section 6)
  acdc_members_analysis_ready.csv     written by notebook section 8, read by the dashboard (git-ignored)
dashboard/app.py              interactive dashboard, D1 bonus (screenshots in dashboard/screenshots/)
report/                       LaTeX report for Deliverable 2 (main.tex + sections/)
scripts/                      extract_notebook_figures.py, make_report_figures.py, setup_git.py, clean_notebook.py, export_notebook.py, fetch_eurostat.py, check_types.py, make_submission.py
.github/workflows/            notebook.yml: runs the notebook on every push and exports it as HTML
docs/EDA_WALKTHROUGH.md       plain-English explanation of every notebook section
docs/DEFENSE_GUIDE.md          how to read the notebook and prepare for the discussion
docs/notebook_course/          LaTeX course that teaches the notebook (make -> ACDC_EDA_Notebook_Course.pdf)
eda_report/                   full LaTeX report on the EDA notebook with its charts and diagrams (make eda-report -> EDA_Report.pdf)
slides/                        LaTeX slides, speaker notes and charts for the EDA discussion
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

## GitHub Action: run the notebook and publish it as HTML

`.github/workflows/notebook.yml` runs on every push and pull request (and by hand from the Actions tab). It:

1. installs the locked environment (`uv sync --locked`);
2. checks that committed notebooks have no outputs or machine metadata, so it turns red if somebody pushed without
   running `scripts/setup_git.py`;
3. type-checks the code (`scripts/check_types.py`);
4. runs the notebook from scratch and exports it as one self-contained HTML page (`scripts/export_notebook.py`);
5. keeps `build/` for 30 days as the **eda-notebook** artifact: open the run in the Actions tab and download it.

The HTML is the notebook as a reader sees it, with all outputs and charts, which is handy to share or to review. A red run
means the notebook no longer runs from scratch, or the types or the notebook cleanliness check failed.

To get the same files on your machine: `uv run python scripts/export_notebook.py` (writes `build/`, which is git-ignored).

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
uv run python scripts/make_submission.py d1 --execute      # Deliverable 1
uv run python scripts/make_submission.py d2 --execute      # Deliverable 2 (also compiles the report)
```

`--execute` runs the notebook(s) from scratch in the project environment and ships the executed copy, because the
notebooks stored in git have no outputs. Your working files are not changed.

The script writes to `submission/` (git-ignored):

- the two files to upload, with the exact names the guide requires (`Group01_EDA_Code.ipynb` and `Group01_EDA_Slides.pdf`,
  or `Group01_Clustering_Code.ipynb` and `Group01_Clustering_Report.pdf`);
- `Group01_D1_package.zip` / `Group01_D2_package.zip` with everything needed to re-run the work (notebook, dataset,
  external data, dashboard, `pyproject.toml` and `uv.lock`, this README).

Before building, it checks that the notebook has no error outputs and that every code cell was run (without `--execute`
it needs a notebook you already ran), and afterwards it lists placeholders still in the files (member names, `TODO`,
`Placeholder` in the report).
The slides are LaTeX (`slides/main.tex`); `make slides` (from the project folder) builds `slides/Group01_EDA_Slides.pdf`, and the submission script does it for you. Speaker notes are in `slides/SPEAKER_NOTES.md`. The charts are redrawn from the notebook output with `uv run python scripts/make_slide_figures.py`. Use `--allow-missing` to build before the slides or the
report exist, and `--help` for the other options.

## Rules to remember (from `guide.md`)

- Name files exactly `GroupXX_...` as above; slides: 3 to 5 content slides excluding the cover.
- Deliverable 2's report needs an AI Usage Statement naming every AI tool used and how; student contribution must
  exceed AI contribution, so the interpretation and recommendations must be the group's own analysis.
- Every decision on the data needs a stated reason backed by evidence (see the decision log, section 3.7 of the notebook).
