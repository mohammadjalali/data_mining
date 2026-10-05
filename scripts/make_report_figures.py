"""Draw the extra charts used in the EDA report (eda_report/) from the analysis-ready table the notebook writes.

Usage (from the project folder, after running the notebook once):
    uv run python scripts/make_report_figures.py
The charts that come straight from the notebook (eda_report/figures/nb_*.png) are not redrawn here.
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
GROUPS = ["New members", "Early leavers", "Engaged, then left", "Paying but absent", "Long-standing heavy users"]
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 200})


def group_profile(df: pd.DataFrame) -> None:
    """Median of each variable per preview group, shown as a heat map of z-scores so the groups can be compared at a glance."""
    view = df.dropna(subset=["preview_group"]).copy()
    view["still_active"] = view["is_active"].astype(float)
    columns = {"lifetime_value": "lifetime value", "utilization_ratio": "utilization", "tenure_days": "tenure (days)",
               "avg_weekly_visits": "weekly visits", "addon_breadth": "add-ons used", "recency_days": "recency (days)",
               "n_renewals": "renewals", "still_active": "share still active"}
    table = view.groupby("preview_group")[list(columns)].agg("median").reindex(GROUPS)
    table["still_active"] = view.groupby("preview_group")["still_active"].mean().reindex(GROUPS)
    table["addon_breadth"] = view.groupby("preview_group")["addon_breadth"].mean().reindex(GROUPS)
    table["n_renewals"] = view.groupby("preview_group")["n_renewals"].mean().reindex(GROUPS)
    z = (table - table.mean()) / table.std()
    fig, ax = plt.subplots(figsize=(8.6, 3.6))
    image = ax.imshow(z.to_numpy(dtype=float), cmap="RdBu_r", vmin=-2, vmax=2, aspect="auto")
    ax.set_xticks(range(len(columns)), list(columns.values()), rotation=30, ha="right")
    ax.set_yticks(range(len(GROUPS)), [f"{g} ({int((view['preview_group'] == g).sum()):,})" for g in GROUPS])
    values = table.to_numpy(dtype=float)
    for r in range(len(GROUPS)):
        for c in range(len(columns)):
            value = values[r, c]
            ax.text(c, r, f"{value:,.2f}" if abs(value) < 10 else f"{value:,.0f}", ha="center", va="center", fontsize=8.5)
    ax.spines[:].set_visible(False)
    fig.colorbar(image, ax=ax, label="relative to the other groups", shrink=0.8)
    fig.tight_layout()
    fig.savefig(OUT / "group_profile.png")


def lifecycle(df: pd.DataFrame) -> None:
    """Tenure of active and ended members, to show the lifecycle split behind the preview groups."""
    known = df.dropna(subset=["tenure_days"])
    fig, ax = plt.subplots(figsize=(7, 3.4))
    bins = [float(edge) for edge in np.linspace(0, 1100, 45)]
    ax.hist(known.loc[~known["is_active"], "tenure_days"], bins=bins, color=GREY, alpha=0.85, label="ended")
    ax.hist(known.loc[known["is_active"], "tenure_days"], bins=bins, color=ORANGE, alpha=0.85, label="active")
    ax.set(xlabel="tenure (days)", ylabel="members")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUT / "lifecycle_tenure.png")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(ROOT / "data" / "acdc_members_analysis_ready.csv")
    group_profile(df)
    lifecycle(df)
    print("Wrote group_profile.png and lifecycle_tenure.png to", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
