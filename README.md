# ACDC Member Segmentation (Group 37)

[![Demo of the 3D cluster view and the interactive dendrogram](docs/media/demo.gif)](https://mohammadjalali.github.io/data_mining/)

**Try it:** [3D cluster view](https://mohammadjalali.github.io/data_mining/clusters.html) ·
[Interactive dendrogram](https://mohammadjalali.github.io/data_mining/dendrogram.html) ·
[Full demo video (3 minutes)](docs/media/demo.mp4)

Data mining course project: we segment the members of a coworking space (ACDC) with unsupervised learning,
following CRISP-DM. The assignment is in `guide.md`.

## What is here

| Path | Content |
|---|---|
| `notebooks/Group37_EDA_Code.ipynb` | Deliverable 1: exploratory data analysis |
| `notebooks/Group37_EDA_Bonus.ipynb` | Deliverable 1 bonus: multidimensional outliers and dashboard |
| `slides/` | Deliverable 1 slides |
| `dashboard/` | Deliverable 1 interactive dashboard |
| `notebooks/Group37_Clustering_Code/` | Deliverable 2: the clustering notebooks, 01 to 04 |
| `report/` | Deliverable 2 report (LaTeX) |
| `interactive/` | Deliverable 2 bonus: 3D cluster view and interactive dendrogram |
| `data/` | The assignment dataset |
| `scripts/` | Helpers to build, check and package the work |

## Run it

You need [uv](https://docs.astral.sh/uv/). From the project folder:

```bash
uv sync
uv run jupyter lab
```

Run the notebooks in this environment (pandas 3).

- **EDA:** run `Group37_EDA_Code.ipynb` first, then `Group37_EDA_Bonus.ipynb`.
- **Clustering:** run the notebooks in `Group37_Clustering_Code/` in order, 01 to 04.
- **Dashboard:** `uv run streamlit run dashboard/app.py` (after the EDA notebook).
- **Interactive pages:** `uv run python scripts/build_site.py`, then `cd interactive && python3 -m http.server 8000`
  and open http://localhost:8000.
- **Report:** `cd report && make` (needs LaTeX).

The committed notebooks have no outputs, so run them to see the results and charts.

## Use of AI

We used Claude (Anthropic). The AI Usage Statement is in `report/sections/annexes.tex`.
