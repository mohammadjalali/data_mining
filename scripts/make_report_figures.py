"""Draw the extra chart used in the EDA report (eda_report/) from the analysis-ready table the notebook writes.

Usage (from the project folder, after running the notebook once):
    uv run python scripts/make_report_figures.py
The charts that come straight from the notebook are saved by scripts/extract_notebook_figures.py.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "eda_report" / "figures"
BLUE, ORANGE, GREY = "#2F5D8C", "#D9822B", "#8C8C8C"
plt.rcParams.update(
    {
        "font.size": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.dpi": 200,
    }
)


def lifecycle(df: pd.DataFrame) -> None:
    """Tenure of active and ended members, to show the lifecycle split between early leavers and long-standing members."""
    known = df.dropna(subset=["tenure_days"])
    fig, ax = plt.subplots(figsize=(7, 3.4))
    bins = [float(edge) for edge in np.linspace(0, 1100, 45)]
    ax.hist(
        known.loc[~known["is_active"], "tenure_days"],
        bins=bins,
        color=GREY,
        alpha=0.85,
        label="ended",
    )
    ax.hist(
        known.loc[known["is_active"], "tenure_days"],
        bins=bins,
        color=ORANGE,
        alpha=0.85,
        label="active",
    )
    ax.set(xlabel="tenure (days)", ylabel="members")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUT / "lifecycle_tenure.png")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(ROOT / "data" / "acdc_members_analysis_ready.csv")
    lifecycle(df)
    print("Wrote lifecycle_tenure.png to", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
