"""Figures for the Group 37 teaching guide (white background, no grid or frame)."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Circle, FancyBboxPatch

OUT = Path(__file__).parent / "figs"
INK, CORAL, TEAL, GREY, GOLD = "#1B2433", "#E76F51", "#2A9D8F", "#B8C0CC", "#E9C46A"
plt.rcParams.update(
    {
        "font.size": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "axes.grid": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
    }
)
df = pd.read_csv(Path(__file__).parents[2] / "data" / "acdc_members_analysis_ready.csv")


def save(name: str) -> None:
    plt.savefig(OUT / name, dpi=200, bbox_inches="tight")
    plt.close()


# 1. CRISP-DM
fig, ax = plt.subplots(figsize=(9, 2.4))
steps = [
    "Business\nunderstanding",
    "Data\nunderstanding",
    "Data\npreparation",
    "Modeling",
    "Evaluation",
    "Deployment",
]
for i, s in enumerate(steps):
    col = TEAL if i < 2 else (GOLD if i == 2 else GREY)
    ax.add_patch(
        FancyBboxPatch(
            (i * 1.5, 0), 1.35, 1, boxstyle="round,pad=0.02", fc=col, ec="none"
        )
    )
    ax.text(i * 1.5 + 0.675, 0.5, s, ha="center", va="center", fontsize=9.5, color=INK)
ax.text(1.5, 1.25, "Deliverable 1 (slides)", ha="center", color=TEAL, fontweight="bold")
ax.text(
    3.0,
    -0.35,
    "partly (repairs without guessing, engineered features)",
    ha="center",
    color="#8a6d1d",
    fontsize=8.5,
)
ax.text(
    6.0, 1.25, "Deliverable 2 (clustering)", ha="center", color=INK, fontweight="bold"
)
ax.set_xlim(-0.1, 9.1)
ax.set_ylim(-0.6, 1.6)
ax.axis("off")
save("crispdm.png")

# 2. Scale: invented example A vs B
fig, axs = plt.subplots(1, 2, figsize=(9, 3))
labels = ["lifetime\nvalue", "visits\nper week", "tenure\ndays"]
raw = np.array([6000, 2, 300], float) ** 2
z = (
    np.array([1.1, 1.0, 1.2]) ** 2
)  # illustrative: after z-scoring all differences are of similar size
axs[0].bar(labels, raw / raw.sum() * 100, color=[CORAL, GREY, GREY])
axs[0].set_title("Raw units: value decides everything", fontsize=10)
axs[1].bar(labels, z / z.sum() * 100, color=[TEAL] * 3)
axs[1].set_title("After z-score: each variable counts", fontsize=10)
for a in axs:
    a.set_ylim(0, 105)
    a.set_ylabel("share of squared distance (%)")
    for p in a.patches:
        a.text(
            p.get_x() + p.get_width() / 2,
            p.get_height() + 2,
            f"{p.get_height():.0f}%",
            ha="center",
        )
fig.text(
    0.5,
    -0.04,
    "Member A (8,000 / 3 / 400) vs member B (2,000 / 1 / 100): invented example. Right panel is illustrative.",
    ha="center",
    fontsize=8.5,
)
plt.tight_layout()
save("scale.png")

# 3. Pearson vs Spearman on real data
d = df[["tenure_days", "lifetime_value"]].dropna()
pr = d.corr().iloc[0, 1]
sp = d.corr(method="spearman").iloc[0, 1]
fig, axs = plt.subplots(1, 2, figsize=(9, 3.4))
axs[0].scatter(d.tenure_days, d.lifetime_value, s=3, alpha=0.25, color=TEAL)
axs[0].set_title(f"Raw values: Pearson = {pr:.2f}", fontsize=10)
axs[1].scatter(
    d.tenure_days.rank(), d.lifetime_value.rank(), s=3, alpha=0.25, color=CORAL
)
axs[1].set_title(f"Ranks: Spearman = {sp:.2f}", fontsize=10)
axs[0].set_xlabel("tenure (days)")
axs[0].set_ylabel("lifetime value")
axs[1].set_xlabel("rank of tenure")
axs[1].set_ylabel("rank of value")
plt.tight_layout()
save("pearson_spearman.png")

# 4. Utilization chart (values from slide 3)
tiers = ["hot desk", "flex", "dedicated\ndesk", "full time", "private\noffice"]
ended = [0.46, 0.61, 0.83, 0.55, 0.18]
active = [0.52, 0.38, 0.06, 0.05, 0.13]
x = np.arange(5)
fig, ax = plt.subplots(figsize=(8, 3.4))
ax.bar(x - 0.2, ended, 0.4, color=TEAL, label="ended")
ax.bar(x + 0.2, active, 0.4, color=CORAL, label="no end date")
for xi, (e, a) in enumerate(zip(ended, active)):
    ax.text(xi - 0.2, e + 0.02, f"{e:.2f}", ha="center", fontsize=9)
    ax.text(xi + 0.2, a + 0.02, f"{a:.2f}", ha="center", fontsize=9)
ax.set_xticks(x, tiers)
ax.set_ylabel("median utilization")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, frameon=False)
ax.annotate(
    "paying but absent?",
    xy=(2.2, 0.1),
    xytext=(2.9, 0.78),
    color=CORAL,
    arrowprops=dict(arrowstyle="->", color=CORAL),
)
save("utilization.png")

# 5. Outlier overlap
fig, ax = plt.subplots(figsize=(6, 3))
ax.add_patch(Circle((1.1, 0), 1.0, fc=TEAL, alpha=0.45, ec="none"))
ax.add_patch(Circle((2.1, 0), 1.0, fc=CORAL, alpha=0.45, ec="none"))
ax.text(0.6, 0, "136\nonly k-NN", ha="center", va="center")
ax.text(2.6, 0, "136\nonly Isolation\nForest", ha="center", va="center")
ax.text(1.6, 0, "19\nboth", ha="center", va="center", fontweight="bold")
ax.text(1.6, 1.25, "155 + 155 flagged, 291 by either", ha="center")
ax.set_xlim(-0.2, 3.4)
ax.set_ylim(-1.2, 1.6)
ax.set_aspect("equal")
ax.axis("off")
save("outliers.png")

# 6. Curse of dimensionality
fig, ax = plt.subplots(figsize=(6, 3))
ax.plot([2, 8], [0.6, 0.3], "o-", color=CORAL)
ax.set_xlabel("number of variables")
ax.set_ylabel("spread of distances\n(std / mean)")
ax.text(2, 0.62, "0.6", ha="center")
ax.text(8, 0.32, "0.3", ha="center")
ax.set_ylim(0, 0.75)
ax.set_xlim(1, 9)
ax.text(
    5,
    0.5,
    "more variables: everybody looks\nequally far away",
    ha="center",
    color=INK,
    fontsize=9.5,
)
save("dimensionality.png")

# 7. Hypothesis group sizes
g = [
    "Established\nhigh-value",
    "Paying but\nabsent",
    "New engaged\nregulars",
    "Short-stay\nlight users",
    "Add-on\nheavy",
]
v = [20, 7, 9, 30, 15]
fig, ax = plt.subplots(figsize=(8, 3))
ax.bar(g, v, color=[TEAL, CORAL, GOLD, GREY, "#6C8EAD"])
for i, s in enumerate(v):
    ax.text(i, s + 0.8, f"{s}%", ha="center")
ax.set_ylabel("% of members")
ax.set_ylim(0, 36)
save("groups.png")
