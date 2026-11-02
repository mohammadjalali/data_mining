"""Draw the charts used in the Deliverable 1 slides from the analysis-ready table the notebook writes.

Usage (from the project folder, after running the notebook once):
    uv run python scripts/make_slide_figures.py
Writes slides/figures/*.png. Every number on a slide comes from the notebook; these charts only redraw it.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "slides" / "figures"
BLUE, ORANGE, GREY = "#2F5D8C", "#D9822B", "#8C8C8C"
TIERS = ["hot_desk", "flex", "dedicated_desk", "full_time", "private_office"]
plt.rcParams.update(
    {
        "font.size": 13,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.dpi": 200,
    }
)


def clean_axes(ax: Axes) -> None:
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)


def churn_by_tier(df: pd.DataFrame) -> None:
    """Share of members who already ended, per plan tier."""
    ended = (1 - df.groupby("plan_tier_clean")["is_active"].mean()).reindex(TIERS) * 100
    fig, ax = plt.subplots(figsize=(6, 3.4))
    ax.bar([t.replace("_", " ") for t in TIERS], ended, color=BLUE)
    for i, value in enumerate(ended):
        ax.text(i, value + 1.5, f"{value:.0f}%", ha="center")
    ax.set(ylabel="members who have ended (%)", ylim=(0, 100))
    ax.tick_params(axis="x", labelrotation=20)
    clean_axes(ax)
    fig.tight_layout()
    fig.savefig(OUT / "churn_by_tier.png")


def paying_but_absent(df: pd.DataFrame) -> None:
    """Median share of the plan used, active vs ended members, in the three premium tiers."""
    premium = ["dedicated_desk", "full_time", "private_office"]
    median = (
        df[df["plan_tier_clean"].isin(premium)]
        .groupby(["plan_tier_clean", "is_active"])["utilization_ratio"]
        .median()
        .unstack()
        .reindex(premium)
    )
    x = np.arange(len(premium))
    left, active = (
        median[False].to_numpy(dtype=float),
        median[True].to_numpy(dtype=float),
    )
    fig, ax = plt.subplots(figsize=(6, 3.6))
    ax.bar(x - 0.2, left, 0.4, color=GREY, label="members who left")
    ax.bar(x + 0.2, active, 0.4, color=ORANGE, label="members still active")
    for i in range(len(premium)):
        ax.text(i - 0.2, left[i] + 0.02, f"{left[i]:.2f}", ha="center", fontsize=11)
        ax.text(i + 0.2, active[i] + 0.02, f"{active[i]:.2f}", ha="center", fontsize=11)
    ax.set_xticks(x, [t.replace("_", " ") for t in premium])
    ax.set(ylabel="share of the plan used (median)", ylim=(0, 1))
    ax.legend(frameon=False, loc="upper right")
    clean_axes(ax)
    fig.tight_layout()
    fig.savefig(OUT / "paying_but_absent.png")


def value_vs_use(df: pd.DataFrame) -> None:
    """Lifetime value (log scale) against the share of the plan used, with the paying-but-absent members highlighted."""
    known = df.dropna(subset=["lifetime_value", "utilization_ratio"])
    known = known[known["lifetime_value"] > 0]
    absent = known["paying_but_absent"]
    fig, ax = plt.subplots(figsize=(8.2, 3.8))
    ax.scatter(
        known.loc[~absent, "lifetime_value"],
        known.loc[~absent, "utilization_ratio"].clip(upper=1.5),
        s=5,
        alpha=0.25,
        color=GREY,
        label="other members",
    )
    ax.scatter(
        known.loc[absent, "lifetime_value"],
        known.loc[absent, "utilization_ratio"].clip(upper=1.5),
        s=7,
        alpha=0.5,
        color=ORANGE,
        label="paying but absent",
    )
    ax.set(
        xscale="log",
        xlabel="lifetime value (log scale)",
        ylabel="share of the plan used",
    )
    legend = ax.legend(frameon=False, fontsize=10, loc="upper left", markerscale=3)
    for handle in legend.legend_handles:
        if handle is not None:
            handle.set_alpha(1)
    clean_axes(ax)
    fig.tight_layout()
    fig.savefig(OUT / "value_vs_use.png")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(ROOT / "data" / "acdc_members_analysis_ready.csv")
    churn_by_tier(df)
    paying_but_absent(df)
    value_vs_use(df)
    print(
        "Wrote",
        ", ".join(sorted(p.name for p in OUT.glob("*.png"))),
        "to",
        OUT.relative_to(ROOT),
    )


if __name__ == "__main__":
    main()
