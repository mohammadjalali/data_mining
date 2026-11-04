"""Re-draw the teaching figures of the project walkthrough from data/acdc_members.csv.

Run from the repository root:  uv run python docs/project_walkthrough/figs/make_figs.py
The notebook cleaning is reproduced by running its code cells (read only), see nbrun.py.
Chart style (project rule): white background, no grid, no frame, legends off the data.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.colors import PowerNorm

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nbrun  # noqa: E402

OUT = Path(__file__).resolve().parent
BLUE, ORANGE, GREY, TEAL, PLUM, RED = "#2F5D8C", "#C96F12", "#9AA5B4", "#1F8A7D", "#B03A5B", "#C0392B"
TIER_COL = {"hot_desk": "#9AA5B4", "flex": "#2F5D8C", "dedicated_desk": "#1F8A7D", "full_time": "#C96F12", "private_office": "#B03A5B"}
plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "axes.grid": False, "axes.spines.top": False, "axes.spines.right": False,
    "axes.spines.left": False, "axes.spines.bottom": False, "font.size": 9,
    "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "legend.frameon": False, "xtick.bottom": True, "ytick.left": False,
})


def save(fig: Any, name: str) -> None:
    fig.savefig(OUT / f"{name}.png", dpi=170, bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


def bar_labels(ax: Axes, fmt: str = "{:.1f}", horizontal: bool = True) -> None:
    for p in ax.patches:
        if horizontal:
            w = p.get_width()
            ax.text(w, p.get_y() + p.get_height() / 2, " " + fmt.format(w), va="center", fontsize=8)
        else:
            h = p.get_height()
            ax.text(p.get_x() + p.get_width() / 2, h, fmt.format(h), ha="center", va="bottom", fontsize=8)


ns = nbrun.run()
raw: pd.DataFrame = ns["df_original"]
rp: pd.DataFrame = ns["df_rawparsed"]  # parsed, labels merged, before the repairs (15,465 rows)
pre: pd.DataFrame = ns["df_pre"]  # repaired, before duplicates are dropped (15,465 rows)
df: pd.DataFrame = ns["df"]  # final table (15,109 rows)
tiers: list[str] = ns["tier_order"]
snap = ns["snapshot_date"]


# ---------------------------------------------------------------- chapter 1
def m01() -> None:
    before = raw.isna().mean() * 100
    before = before[before > 0].sort_values()
    cols = ["age", "plan_tier_clean", "entitled_visits_last_period", "n_renewals", "n_colleagues_on_account", "meeting_room_hours", "guest_passes_issued", "lifetime_value"]
    after = df[cols].isna().mean() * 100
    after = after[after > 0].sort_values()
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.2))
    axs[0].barh(before.index, before.values, color=GREY)
    axs[0].set_title("Before: raw file (15,465 rows)")
    bar_labels(axs[0])
    axs[1].barh(after.index, after.values, color=BLUE)
    axs[1].set_title("After: repaired table (15,109 rows)")
    bar_labels(axs[1])
    for a in axs:
        a.set_xlim(0, 21)
        a.set_xlabel("% of members with a gap")
    fig.tight_layout()
    save(fig, "M01_missing")


def m02() -> None:
    cols = ["age", "n_colleagues_on_account", "plan_days_per_week", "days_since_last_visit", "total_visits", "meeting_room_hours", "event_space_hours", "guest_passes_issued", "n_renewals"]
    lo_hi = {"age": (16, 100), "n_colleagues_on_account": (0, 1e5), "plan_days_per_week": (2, 7), "days_since_last_visit": (0, 1095), "total_visits": (0, 1e5), "meeting_room_hours": (0, 26280), "event_space_hours": (0, 1e5), "guest_passes_issued": (0, 1e5), "n_renewals": (0, 1e5)}
    stat = raw[cols].agg(["min", "median", "max"]).T
    fig, ax = plt.subplots(figsize=(8.5, 4))
    for i, c in enumerate(cols[::-1]):
        lo, hi = lo_hi[c]
        ax.barh(i, hi - lo, left=lo, height=0.6, color="#DCE8F5")
        ax.plot([stat.loc[c, "min"], stat.loc[c, "max"]], [i, i], color=GREY, lw=2)
        ax.scatter([stat.loc[c, "min"], stat.loc[c, "max"]], [i, i], color=RED, s=22, zorder=3)
        ax.scatter([stat.loc[c, "median"]], [i], color=BLUE, s=30, zorder=4)
        ax.text(1.6e5, i, f"{stat.loc[c,'min']:,.0f} / {stat.loc[c,'median']:,.0f} / {stat.loc[c,'max']:,.0f}", va="center", fontsize=7.5)
    ax.set_yticks(range(len(cols)))
    ax.set_yticklabels(cols[::-1])
    ax.set_xscale("symlog", linthresh=10)
    ax.set_xlim(-1500, 1e5)
    ax.set_xlabel("value (symlog axis). Light band = possible range. Red = min and max, blue = median")
    ax.text(1.6e5, len(cols) - 0.35, "min / median / max", fontsize=7.5, fontweight="bold")
    save(fig, "M02_minmax")


# ---------------------------------------------------------------- chapter 2
def m03() -> None:
    cols = ["lifetime_value", "membership_start", "membership_end", "last_badge_swipe"]
    fig, axs = plt.subplots(1, 4, figsize=(11, 2.6))
    for ax, c in zip(axs, cols):
        s = raw[c].dropna().astype(str).str.replace(r"\d", "9", regex=True).str.replace(r"[A-Za-z]+", "a", regex=True)
        vc = s.value_counts().head(5)[::-1]
        ax.barh(vc.index, vc.values, color=BLUE)
        ax.set_title(c, fontsize=9)
        for p in ax.patches:
            ax.text(p.get_width(), p.get_y() + p.get_height() / 2, f" {int(p.get_width()):,}", va="center", fontsize=7.5)
        ax.set_xlim(0, vc.max() * 1.45)
        ax.set_xticks([])
        ax.tick_params(axis="y", labelsize=7.5)
    fig.tight_layout()
    save(fig, "M03_shapes")


def m04() -> None:
    fig, axs = plt.subplots(1, 4, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1.6, 1, 1.6, 1]})
    for k, (rawc, cleanc, nm) in enumerate([("country", "country_clean", "country"), ("plan_tier", "plan_tier_clean", "plan tier")]):
        a, b = axs[2 * k], axs[2 * k + 1]
        v = raw[rawc].value_counts().sort_values()
        a.barh([repr(x) for x in v.index], v.values, color=GREY)
        a.set_title(f"{nm}: {len(v)} raw labels")
        a.tick_params(axis="y", labelsize=6 if len(v) > 20 else 8)
        w = rp[cleanc].value_counts().sort_values()
        b.barh(w.index.astype(str), w.values, color=BLUE)
        b.set_title(f"{len(w)} clean")
        b.tick_params(axis="y", labelsize=8)
        a.set_xscale("log")
        a.set_xticks([])
        a.minorticks_off()
        b.set_xlim(0, w.max() * 1.25)
        b.set_xticks([])
        for p_ in b.patches:
            b.text(p_.get_width(), p_.get_y() + p_.get_height() / 2, f" {int(p_.get_width()):,}", va="center", fontsize=7.5)
        for p_ in a.patches:
            a.text(p_.get_width(), p_.get_y() + p_.get_height() / 2, f" {int(p_.get_width()):,}", va="center", fontsize=5.5 if len(v) > 20 else 7)
    fig.tight_layout()
    save(fig, "M04_labels")


def m05() -> None:
    res = {}
    for c in ["membership_start", "membership_end", "last_badge_swipe"]:
        r = raw[c]
        naive = pd.to_datetime(r, format="mixed", dayfirst=True)
        iso = r.str.match(r"^\d{4}-\d{2}-\d{2}$")
        expl = pd.Series(pd.NaT, index=r.index, dtype="datetime64[us]")
        expl[iso] = pd.to_datetime(r[iso], format="%Y-%m-%d")
        expl[~iso] = pd.to_datetime(r[~iso], format="%d/%m/%Y")
        res[c] = int((naive != expl).sum())
    print("M05", res)
    fig, ax = plt.subplots(figsize=(5.5, 2.8))
    ax.bar(list(res), list(res.values()), color=ORANGE, width=0.55)
    bar_labels(ax, "{:,.0f}", horizontal=False)
    ax.set_yticks([])
    ax.set_title("Dates the shortcut reads wrongly")
    save(fig, "M05_dates")


def m06() -> None:
    sub = rp.sample(60, random_state=3).sort_values("membership_start").reset_index(drop=True)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), gridspec_kw={"width_ratios": [1.3, 1]})
    ax = axs[0]
    for i, r in sub.iterrows():
        end = snap if r["is_active"] else r["membership_end"]
        ax.plot([r["membership_start"], end], [i, i], color=ORANGE if r["is_active"] else BLUE, lw=2, solid_capstyle="butt")
    ax.axvline(snap, color="black", lw=1, ls="--")
    ax.text(snap, 61, "snapshot_date ", fontsize=8, ha="right", va="bottom")
    ax.set_yticks([])
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_title("60 random members (orange = no end date)")
    ax = axs[1]
    d = (snap - rp["last_badge_swipe"]).dt.days
    bins = np.arange(-50, 1250, 40)
    ax.hist(d[rp["is_active"]], bins=bins, color=ORANGE, alpha=0.8, density=True)
    ax.hist(d[~rp["is_active"]], bins=bins, color=BLUE, alpha=0.6, density=True)
    ax.set_xlabel("days from last swipe to snapshot")
    ax.set_yticks([])
    ax.set_title("Last swipe vs extract date")
    ax.text(0.98, 0.95, "orange: no end date\nblue: real end date", transform=ax.transAxes, ha="right", va="top", fontsize=8.5)
    fig.tight_layout()
    save(fig, "M06_timeline")


# ---------------------------------------------------------------- chapter 3
def m07() -> None:
    is999 = rp["days_since_last_visit"] == 999
    exp = ns["expected_recency"]
    fig, ax = plt.subplots(figsize=(5.8, 4.2))
    ax.scatter(exp[~is999], rp.loc[~is999, "days_since_last_visit"], s=2, alpha=0.25, color=BLUE)
    ax.scatter(exp[is999], rp.loc[is999, "days_since_last_visit"], s=2, alpha=0.4, color=ORANGE)
    ax.plot([0, 1100], [0, 1100], color="black", lw=0.8)
    ax.set_ylim(-1000, 1300)
    ax.set_xlim(-60, 1150)
    ax.set_xlabel("recomputed from dates (expected_recency, days)")
    ax.set_ylabel("reported days_since_last_visit")
    ax.text(250, 1080, "the 1,298 rows reported as 999 (orange)", color=ORANGE, fontsize=8)
    ax.text(300, -400, "agree: blue dots on the diagonal", color=BLUE, fontsize=8)
    save(fig, "M07_recency")


def m08() -> None:
    zero = rp["lifetime_value"] == 0
    paid = rp["lifetime_value"] > 0
    fig, ax = plt.subplots(figsize=(6, 3))
    bins = np.arange(0, 1100, 40)
    ax.hist(rp.loc[paid, "tenure_days"], bins=bins, color=BLUE, alpha=0.6, density=True)
    ax.hist(rp.loc[zero, "tenure_days"], bins=bins, color=ORANGE, alpha=0.6, density=True)
    ax.set_xlabel("tenure_days")
    ax.set_yticks([])
    ax.text(0.98, 0.95, "orange: lifetime_value = 0 (1,743)\nblue: lifetime_value > 0 (12,600)", transform=ax.transAxes, ha="right", va="top", fontsize=8.5)
    ax.set_title("Zero-value members stay as long as paying members")
    save(fig, "M08_zero")


def m09() -> None:
    neg = rp["lifetime_value"] < 0
    pos = (rp["lifetime_value"] > 0) & rp["plan_tier_clean"].isin(["hot_desk", "flex"]) & (rp["total_visits"] <= 10) & (rp["total_visits"] >= 0)
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.4))
    bins = np.logspace(0, 4.5, 30)
    axs[0].hist(rp.loc[pos, "lifetime_value"], bins=bins, color=BLUE, alpha=0.6, density=True)
    axs[0].hist(rp.loc[neg, "lifetime_value"].abs(), bins=bins, color=ORANGE, alpha=0.6, density=True)
    axs[0].set_xscale("log")
    axs[0].set_yticks([])
    axs[0].set_xlabel("size of the value (euros)")
    axs[0].set_title("|negative| (orange) vs matched positives (blue)")
    n = rp[neg]
    bad = n["total_visits"] < 0
    axs[1].scatter(n.loc[~bad, "total_visits"], n.loc[~bad, "lifetime_value"], s=14, color=BLUE)
    axs[1].scatter(n.loc[bad, "total_visits"], n.loc[bad, "lifetime_value"], s=14, color=RED)
    axs[1].axvline(0, color="black", lw=0.6)
    axs[1].set_xlabel("total_visits (raw)")
    axs[1].set_ylabel("lifetime_value (negative)")
    axs[1].set_title(f"82 negatives; red = visits also negative ({int(bad.sum())})")
    fig.tight_layout()
    save(fig, "M09_negatives")


def m10() -> None:
    ct = pd.crosstab(rp["plan_tier_clean"], rp["plan_days_per_week"]).reindex(tiers)
    fig, ax = plt.subplots(figsize=(5.8, 3))
    ax.imshow(np.log1p(ct.values), cmap="Blues", aspect="auto")
    for i in range(ct.shape[0]):
        for j in range(ct.shape[1]):
            ax.text(j, i, f"{ct.values[i,j]:,}", ha="center", va="center", fontsize=8.5, color="black" if ct.values[i, j] < 2500 else "white")
    ax.set_xticks(range(ct.shape[1]))
    ax.set_xticklabels(ct.columns)
    ax.set_yticks(range(len(tiers)))
    ax.set_yticklabels(tiers)
    ax.set_xlabel("plan_days_per_week")
    ax.tick_params(length=0)
    save(fig, "M10_tier_days")


def m11() -> None:
    rules = ns["rules"]
    R = pd.concat(rules, axis=1).astype(int)
    short = [k.split(" (")[0].replace("membership_start on the first day of the records", "start on first record day").replace("last_badge_swipe after end/extract date", "swipe after end/extract") for k in R.columns]
    M = R.T.dot(R).values
    n = len(M)
    fig, ax = plt.subplots(figsize=(8.6, 7))
    mask = np.triu(np.ones_like(M, dtype=bool), 1)
    Mm = np.ma.masked_array(M, mask)
    ax.imshow(Mm, cmap="Blues", norm=PowerNorm(0.35, vmin=0, vmax=M[~np.eye(n, dtype=bool)].max() * 1.2))
    for i in range(n):
        for j in range(i):
            if M[i, j] > 0:
                ax.text(j, i, str(M[i, j]), ha="center", va="center", fontsize=5.5, color="black")
    ax.set_xticks(range(n))
    ax.set_xticklabels(short, rotation=90, fontsize=6.5)
    ax.set_yticks(range(n))
    ax.set_yticklabels(short, fontsize=6.5)
    ax.tick_params(length=0)
    save(fig, "M11_cooccur")



def m43() -> None:  # Q3.1 rule register
    reg = pd.Series({k: int(v.sum()) for k, v in ns["rules"].items()}).sort_values()
    fig, ax = plt.subplots(figsize=(8.5, 5))
    ax.barh([k.replace(" (tenure cut off)", "") for k in reg.index], reg.values, color=BLUE)
    for i, n in enumerate(reg):
        ax.text(n, i, f" {n:,} ({n / len(raw):.1%})", va="center", fontsize=7.5)
    ax.tick_params(axis="y", labelsize=7.5)
    ax.set_xlim(0, 2300)
    ax.set_xlabel("members (of 15,465 raw rows)")
    save(fig, "M43_register")

# ---------------------------------------------------------------- chapter 4
def m12() -> None:
    form = pre["avg_weekly_visits"] * ns["days_member"] / 7
    rep = pre["visits_repaired"]
    ok = (~rep) & (pre["total_visits"] > 0) & (form > 0)
    fig, ax = plt.subplots(figsize=(5.4, 4.6))
    ax.scatter(form[ok], pre.loc[ok, "total_visits"], s=2, alpha=0.2, color=BLUE)
    ax.scatter(form[rep], pre.loc[rep, "total_visits"], s=6, alpha=0.7, color=ORANGE)
    ax.plot([1, 1e4], [1, 1e4], color="black", lw=0.8)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("weekly average x weeks (formula)")
    ax.set_ylabel("total_visits")
    ax.text(0.03, 0.95, "blue: normal members\norange: 151 repaired rows\nline: y = x", transform=ax.transAxes, va="top", fontsize=8.5)
    save(fig, "M12_visits")


def m13() -> None:
    lim = 24 * ns["days_member"]
    hrs = rp["meeting_room_hours"]
    rule = ns["rules"]["meeting_room_hours > 24 x days of membership"]
    ok = (hrs > 0) & ~rule
    fig, ax = plt.subplots(figsize=(5.4, 4.4))
    ax.scatter(lim[ok], hrs[ok], s=3, alpha=0.3, color=BLUE)
    ax.scatter(lim[rule], hrs[rule], s=18, color=RED, zorder=3)
    ax.plot([20, 3e4], [20, 3e4], color="black", lw=0.8)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("hours that exist: 24 x days of membership")
    ax.set_ylabel("meeting_room_hours (raw)")
    ax.text(0.03, 0.95, f"red: {int(rule.sum())} rows above the line (set to missing)", transform=ax.transAxes, va="top", fontsize=8.5, color=RED)
    save(fig, "M13_hours")


def m14() -> None:
    rules = ns["rules"]
    b = {
        "plan length not 2/3/5/7": rules["plan_days_per_week not a real plan length"].sum(),
        "entitled visits = 0": rules["entitled_visits_last_period == 0"].sum(),
        "total_visits < 0": rules["total_visits < 0"].sum(),
        "n_renewals < 0": rules["n_renewals < 0"].sum(),
        "n_colleagues = -1": rules["n_colleagues_on_account == -1 (placeholder)"].sum(),
        "negative hours or passes": (rules["meeting_room_hours < 0"] | rules["event_space_hours < 0"] | rules["guest_passes_issued < 0"]).sum(),
        "lifetime_value = 0": rules["lifetime_value == 0 (placeholder?)"].sum(),
        "age < 16 or > 100": (rules["age < 16"] | rules["age > 100"]).sum(),
        "recency < 0": rules["days_since_last_visit < 0"].sum(),
    }
    a = [int(v.sum()) for v in ns["after"].values()]
    s = pd.Series(b).sort_values()
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    y = np.arange(len(s))
    ax.barh(y, s.values, color=GREY, height=0.6)
    ax.scatter([0] * len(s), y, color=TEAL, s=30, zorder=3)
    for yi, v in zip(y, s.values):
        ax.text(v, yi, f" {v:,}  ->  0", va="center", fontsize=8)
    ax.set_yticks(y)
    ax.set_yticklabels(s.index)
    ax.set_xlim(0, 2200)
    ax.set_xlabel("members breaking the rule (grey = before, teal dot = after)")
    print("M14 after", a)
    save(fig, "M14_before_after")


def m15() -> None:
    g1 = df.groupby("plan_tier_clean")["lifetime_value"].apply(lambda s: s.isna().mean() * 100).reindex(tiers)
    g2 = df.groupby("is_active")["lifetime_value"].apply(lambda s: s.isna().mean() * 100)
    fig, axs = plt.subplots(1, 2, figsize=(8.5, 3), gridspec_kw={"width_ratios": [5, 2]}, sharey=True)
    axs[0].bar(g1.index, g1.values, color=BLUE, width=0.6)
    bar_labels(axs[0], "{:.1f}", False)
    axs[0].set_title("missing lifetime_value (%) by tier")
    axs[0].tick_params(axis="x", labelsize=8)
    axs[1].bar(["ended", "active"], [g2[False], g2[True]], color=ORANGE, width=0.5)
    bar_labels(axs[1], "{:.1f}", False)
    axs[1].set_title("by status")
    axs[0].set_ylim(0, 26)
    axs[0].set_yticks([])
    fig.tight_layout()
    save(fig, "M15_mnar")


def m38() -> None:  # Q4.3 start date spike
    fig, ax = plt.subplots(figsize=(6, 2.8))
    ax.hist(rp["membership_start"], bins=60, color=BLUE)
    ax.annotate("597 members start on\n2021-01-01 (first day of the file)", xy=(pd.Timestamp("2021-01-01"), 600), xytext=(pd.Timestamp("2021-08-01"), 540), arrowprops=dict(arrowstyle="->"), fontsize=8.5)
    ax.set_yticks([])
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_title("membership_start")
    save(fig, "M38_start_spike")


def m39() -> None:  # Q4.6 colleagues by account type
    ct = pd.crosstab(rp["n_colleagues_on_account"], rp["is_team_account"])
    fig, ax = plt.subplots(figsize=(6.5, 3))
    x = np.arange(len(ct))
    w = 0.4
    ax.bar(x - w / 2, ct[False], w, color=BLUE)
    ax.bar(x + w / 2, ct[True], w, color=ORANGE)
    ax.set_xticks(x)
    ax.set_xticklabels(ct.index)
    ax.set_yscale("symlog", linthresh=1)
    ax.set_xlabel("n_colleagues_on_account (raw, -1 is the placeholder)")
    ax.set_title("blue: individual accounts, orange: team accounts")
    save(fig, "M39_colleagues")


def m40() -> None:  # Q4.2 recency by status
    fig, ax = plt.subplots(figsize=(6, 3))
    bins = np.arange(0, 400, 10)
    ax.hist(df.loc[df["is_active"], "recency_days"], bins=bins, color=ORANGE, alpha=0.7, density=True)
    ax.hist(df.loc[~df["is_active"], "recency_days"], bins=bins, color=BLUE, alpha=0.6, density=True)
    ax.set_yticks([])
    ax.set_xlabel("recency_days (cut at 400)")
    ax.set_title("recency_days: orange active, blue ended")
    save(fig, "M40_recency_status")


def m41() -> None:  # Q4.9 zero spike
    lv = rp["lifetime_value"].dropna()
    fig, ax = plt.subplots(figsize=(6.4, 3))
    ax.hist(lv[lv > 0], bins=np.logspace(0, 6.6, 55), color=BLUE)
    ax.set_xscale("log")
    ax.set_yticks([])
    ax.text(0.02, 0.9, f"not drawn:\n{int((lv==0).sum()):,} zeros (set to missing)\n{int((lv<0).sum())} negatives (kept)", transform=ax.transAxes, va="top", fontsize=8.5, color=ORANGE)
    ax.set_xlabel("lifetime_value > 0 (log axis)")
    save(fig, "M41_ltv_zero")


# ---------------------------------------------------------------- chapter 5
def m16() -> None:
    dup = np.where(raw["member_id"].duplicated())[0]
    fig, axs = plt.subplots(2, 1, figsize=(8.5, 2.9))
    axs[0].vlines(np.arange(len(raw)), 0, 1, color="#DCE8F5", lw=0.3)
    axs[0].vlines(dup, 0, 1, color=RED, lw=1.2)
    axs[0].set_xlim(0, len(raw))
    axs[0].set_yticks([])
    axs[0].set_title("Position in the file: 15,465 rows, red = repeated ids")
    axs[1].vlines(np.arange(15350, 15465), 0, 1, color="#DCE8F5", lw=2)
    axs[1].vlines(dup, 0, 1, color=RED, lw=3)
    axs[1].set_xlim(15350, 15465)
    axs[1].set_yticks([])
    axs[1].set_title("Zoom on the last 115 rows: the 15 repeats are the last 15")
    fig.tight_layout()
    save(fig, "M16_positions")


def m16b() -> None:
    idn, extra, other = ns["id_num"], ns["extra"], ns["other_id"]
    fig, axs = plt.subplots(2, 1, figsize=(8.5, 2.8))
    axs[0].vlines(idn[~extra], 0, 1, color="#DCE8F5", lw=0.3)
    axs[0].vlines(idn[other], 0, 1, color=RED, lw=0.8)
    axs[0].axvline(15000, color="black", lw=0.8, ls="--")
    axs[0].set_yticks([])
    axs[0].set_xlim(0, 15450)
    axs[0].set_title("member id of the 340 copies under another id (red) vs other members (pale)")
    pos = np.arange(len(idn))
    axs[1].vlines(pos[~extra.values], 0, 1, color="#DCE8F5", lw=0.3)
    axs[1].vlines(pos[other.values], 0, 1, color=RED, lw=0.8)
    axs[1].set_yticks([])
    axs[1].set_xlim(0, len(idn))
    axs[1].set_title("file position of the same copies: spread everywhere")
    fig.tight_layout()
    save(fig, "M16b_id_rug")


def m17() -> None:
    ld = ns["looked_different"]
    a, b = int((~ld).sum()), int(ld.sum())
    fig, ax = plt.subplots(figsize=(6.5, 1.5))
    ax.barh([0], [a], color=BLUE)
    ax.barh([0], [b], left=[a], color=ORANGE)
    ax.text(a / 2, 0, f"{a} groups: identical in raw text", ha="center", va="center", color="white", fontsize=9)
    ax.text(a + b / 2, 0, f"{b} groups: differ in raw text", ha="center", va="center", color="white", fontsize=9)
    ax.set_yticks([])
    ax.set_xticks([])
    ax.set_title("345 groups of copies: would a raw-file test have caught them?")
    save(fig, "M17_raw_vs_clean")


# ---------------------------------------------------------------- chapter 8
def m18() -> None:
    cols = ns["metric_features"][7:]
    fig, axs = plt.subplots(4, 4, figsize=(10, 6), gridspec_kw={"height_ratios": [3, 1, 3, 1]})
    for k, c in enumerate(cols):
        r, cc = (0, k) if k < 4 else (2, k - 4)
        a, b = axs[r, cc], axs[r + 1, cc]
        a.hist(df[c].dropna(), bins=40, color=BLUE)
        a.set_yticks([])
        a.set_title(c, fontsize=8)
        b.boxplot(df[c].dropna(), orientation="horizontal", flierprops=dict(markersize=1.5), boxprops=dict(color=BLUE), medianprops=dict(color=ORANGE))
        b.set_yticks([])
        a.tick_params(labelsize=7)
        b.tick_params(labelsize=7)
        b.set_xlim(a.get_xlim())
    axs[2, 3].axis("off")
    axs[3, 3].axis("off")
    fig.tight_layout()
    save(fig, "M18_hist_rest")


def m18b() -> None:
    s = df["lifetime_value"].dropna()
    s = s[s > 0]
    fig, ax = plt.subplots(figsize=(6.5, 3))
    ax.hist(s, bins=np.logspace(0, 6.6, 55), color=BLUE)
    ax.axvline(s.median(), color=ORANGE, lw=1.6)
    ax.axvline(df["lifetime_value"].mean(), color=RED, lw=1.6)
    ax.set_xscale("log")
    ax.set_yticks([])
    ax.set_xlabel("lifetime_value (log axis)")
    ax.text(df["lifetime_value"].median() * 0.9, ax.get_ylim()[1] * 0.92, "median 1,653", ha="right", color=ORANGE, fontsize=9)
    ax.text(df["lifetime_value"].mean() * 1.1, ax.get_ylim()[1] * 0.92, "mean 7,311", ha="left", color=RED, fontsize=9)
    save(fig, "M18b_mean_median")


def m19() -> None:
    mf = ns["metric_features"]
    sk = df[mf].skew().sort_values(ascending=False)
    med, mean = df[mf].median(), df[mf].mean()
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), gridspec_kw={"width_ratios": [1, 1.1]})
    axs[0].barh(sk.index[::-1], sk.values[::-1], color=BLUE)
    axs[0].axvline(1, color="black", ls="--", lw=0.8)
    bar_labels(axs[0], "{:.1f}")
    axs[0].set_title("skew (dashed line = 1)")
    axs[0].tick_params(axis="y", labelsize=8)
    order = sk.index[::-1]
    for i, c in enumerate(order):
        axs[1].plot([med[c], mean[c]], [i, i], color=GREY, lw=1.5)
        axs[1].scatter([med[c]], [i], color=ORANGE, s=22, zorder=3)
        axs[1].scatter([mean[c]], [i], color=RED, s=22, zorder=3)
    axs[1].set_yticks([])
    axs[1].set_xscale("symlog", linthresh=1)
    axs[1].set_title("median (orange) and mean (red), symlog axis")
    fig.tight_layout()
    save(fig, "M19_skew")


def m20() -> None:
    d = df.dropna(subset=["lifetime_value"])
    d = d[d["lifetime_value"] > 0]
    rng = np.random.default_rng(0)
    p99 = df["lifetime_value"].quantile(0.99)
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    for i, t in enumerate(tiers):
        v = d.loc[d["plan_tier_clean"] == t, "lifetime_value"]
        ax.scatter(v, i + rng.uniform(-0.3, 0.3, len(v)), s=2.5, alpha=0.35, color=TIER_COL[t])
    for x, lab, yy, ha in [(p99, f"99th pct {p99:,.0f} ", 4.75, "right"), (1e5, " 100,000", 4.75, "left"), (1e6, " 1,000,000", 4.75, "left")]:
        ax.axvline(x, color="black", lw=0.8, ls="--")
        ax.text(x, yy, lab, fontsize=8, ha=ha)
    ax.set_xscale("log")
    ax.set_yticks(range(5))
    ax.set_yticklabels(tiers)
    ax.set_xlabel("lifetime_value (log axis)")
    print("M20 n>1e5", int((df.lifetime_value > 1e5).sum()), "n>1e6", int((df.lifetime_value > 1e6).sum()), "p99", p99)
    save(fig, "M20_ltv_tail")


def m21() -> None:
    fl = ns["flag_features"]
    s = (df[fl].astype(float).mean() * 100).sort_values()
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.barh(s.index, s.values, color=BLUE)
    bar_labels(ax, "{:.1f}%")
    ax.axvline(5, color=RED, ls="--", lw=0.8)
    ax.text(5.3, 0.2, "5%", color=RED, fontsize=8)
    ax.set_xlim(0, 40)
    ax.set_xticks([])
    save(fig, "M21_addons")


# ---------------------------------------------------------------- chapter 9
def m22() -> None:
    d = df[["tenure_days", "lifetime_value"]].dropna()
    r = d.corr().iloc[0, 1]
    rho = d.corr(method="spearman").iloc[0, 1]
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.8))
    axs[0].scatter(d["tenure_days"], d["lifetime_value"], s=2, alpha=0.2, color=BLUE)
    axs[0].set_title(f"raw values: Pearson r = {r:.2f}")
    axs[0].set_xlabel("tenure_days")
    axs[0].set_ylabel("lifetime_value")
    axs[1].scatter(d["tenure_days"].rank(pct=True), d["lifetime_value"].rank(pct=True), s=2, alpha=0.2, color=ORANGE)
    axs[1].set_title(f"ranks: Spearman rho = {rho:.2f}")
    axs[1].set_xlabel("rank of tenure_days (0 to 1)")
    axs[1].set_ylabel("rank of lifetime_value")
    fig.tight_layout()
    save(fig, "M22_pearson_spearman")


def m42() -> None:  # toy correlations
    rng = np.random.default_rng(5)
    fig, axs = plt.subplots(1, 3, figsize=(9, 2.5))
    for a, r in zip(axs, (0.9, 0.0, -0.8)):
        x = rng.multivariate_normal([0, 0], [[1, r], [r, 1]], 300)
        a.scatter(x[:, 0], x[:, 1], s=4, color=BLUE)
        a.set_title(f"r = {r}")
        a.set_xticks([])
        a.set_yticks([])
    fig.tight_layout()
    save(fig, "M42_toy_r")


def m23() -> None:
    ct = pd.crosstab(df["plan_tier_clean"], df["is_active"], normalize="index").reindex(tiers) * 100
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.barh(ct.index[::-1], ct[False].values[::-1], color=BLUE)
    ax.barh(ct.index[::-1], ct[True].values[::-1], left=ct[False].values[::-1], color=ORANGE)
    for i, v in enumerate(ct[True].values[::-1]):
        ax.text(100 - v / 2, i, f"{v:.0f}%", ha="center", va="center", color="white", fontsize=9)
    ax.set_xticks([])
    ax.set_title("share active (orange) and ended (blue) within each tier")
    save(fig, "M23_active_by_tier")


def m24() -> None:
    g = df.groupby("plan_tier_clean")
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.2), sharey=True)
    for ax, col, ttl in zip(axs, ["avg_weekly_visits", "lifetime_value"], ["avg_weekly_visits", "lifetime_value (log axis)"]):
        med, q1, q3 = g[col].median().reindex(tiers), g[col].quantile(0.25).reindex(tiers), g[col].quantile(0.75).reindex(tiers)
        y = np.arange(5)
        ax.hlines(y, q1, q3, color=GREY, lw=4)
        ax.scatter(med, y, color=BLUE, s=35, zorder=3)
        ax.set_yticks(y)
        ax.set_yticklabels(tiers)
        ax.set_title(ttl)
        if col == "lifetime_value":
            ax.set_xscale("log")
    fig.tight_layout()
    save(fig, "M24_tier_profile")


def m25() -> None:
    r = df.loc[df["is_active"], "recency_days"]
    fig, ax = plt.subplots(figsize=(6.4, 3))
    ax.hist(r, bins=np.arange(0, 1250, 20), color=ORANGE)
    ax.set_yscale("log")
    ax.axvline(180, color="black", ls="--", lw=0.8)
    ax.text(450, 150, f"{int((r > 180).sum())} of {len(r):,} active members\nhave not swiped for 180+ days", fontsize=8.5)
    ax.set_xlabel("recency_days of active members")
    ax.set_title("Active is not the same as engaged")
    save(fig, "M25_stale")


# ---------------------------------------------------------------- chapter 10
def m26() -> None:
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3))
    axs[0].hist(df["utilization_ratio"].dropna(), bins=40, color=BLUE)
    axs[0].set_yticks([])
    axs[0].set_title("utilization_ratio = actual / entitled")
    t = df.groupby(["plan_tier_clean", "is_active"])["utilization_ratio"].median().unstack().reindex(tiers)
    x = np.arange(5)
    w = 0.38
    axs[1].bar(x - w / 2, t[False], w, color=BLUE)
    axs[1].bar(x + w / 2, t[True], w, color=ORANGE)
    for xi, (a, b) in enumerate(zip(t[False], t[True])):
        axs[1].text(xi - w / 2, a, f"{a:.2f}", ha="center", va="bottom", fontsize=7.5)
        axs[1].text(xi + w / 2, b, f"{b:.2f}", ha="center", va="bottom", fontsize=7.5)
    axs[1].set_xticks(x)
    axs[1].set_xticklabels([t_.replace("_", "\n") for t_ in tiers], fontsize=8)
    axs[1].set_yticks([])
    axs[1].set_title("median by tier: ended (blue), active (orange)")
    fig.tight_layout()
    save(fig, "M26_utilization")


def m27() -> None:
    d = df.dropna(subset=["lifetime_value"])
    d = d[(d["lifetime_value"] > 0) & (d["total_visits"] > 0)]
    fig, ax = plt.subplots(figsize=(6, 4.4))
    ax.scatter(d["total_visits"], d["lifetime_value"], s=2, alpha=0.2, color=BLUE)
    xs = np.array([1, 8000])
    for k, xt in [(10, 6000), (100, 2500), (1000, 600)]:
        ax.plot(xs, xs * k, color=ORANGE, lw=0.9)
        ax.text(xt, xt * k * 1.15, f"{k:,} euros per visit", color=ORANGE, fontsize=8, ha="right", rotation=34)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_ylim(5, 4e6)
    ax.set_xlim(1, 8000)
    ax.set_xlabel("total_visits")
    ax.set_ylabel("lifetime_value")
    save(fig, "M27_value_per_visit")


def m28() -> None:
    fig, ax = plt.subplots(figsize=(6.6, 3.2))
    bins = np.linspace(0, 1, 41)
    bottom = np.zeros(40)
    for t in tiers:
        h, _ = np.histogram(df.loc[df["plan_tier_clean"] == t, "rfm_score"].dropna(), bins=bins)
        ax.bar(bins[:-1], h, width=bins[1] - bins[0], bottom=bottom, align="edge", color=TIER_COL[t])
        bottom += h
    ax.set_yticks([])
    ax.set_xlabel("rfm_score")
    for i, t in enumerate(tiers):
        ax.text(0.99, 0.95 - 0.08 * i, t, transform=ax.transAxes, color=TIER_COL[t], ha="right", va="top", fontsize=8.5)
    save(fig, "M28_rfm")


# ---------------------------------------------------------------- chapter 11 and 12
def m29() -> None:
    from scipy.cluster.hierarchy import leaves_list, linkage
    from scipy.spatial.distance import squareform
    nc = ns["num_cols"]
    rho = df[nc].rank().corr()
    D = 1 - rho.abs()
    order = leaves_list(linkage(squareform(D.values, checks=False), "average"))
    rho = rho.iloc[order, order]
    n = len(rho)
    fig, ax = plt.subplots(figsize=(6.5, 5))
    M = np.ma.masked_array(rho.values, np.triu(np.ones_like(rho.values, dtype=bool), 1))
    ax.imshow(M, cmap="RdBu_r", vmin=-1, vmax=1)
    for i in range(n):
        for j in range(i):
            ax.text(j, i, f"{rho.values[i,j]:.2f}", ha="center", va="center", fontsize=7, color="white" if abs(rho.values[i, j]) > 0.65 else "black")
    ax.set_xticks(range(n))
    ax.set_xticklabels(rho.columns, rotation=90, fontsize=8)
    ax.set_yticks(range(n))
    ax.set_yticklabels(rho.columns, fontsize=8)
    ax.tick_params(length=0)
    save(fig, "M29_rank_corr")


def m30() -> None:
    sh = ns["share"].sort_values("raw units", ascending=False)
    fig, ax = plt.subplots(figsize=(6.8, 3.2))
    cmap = plt.get_cmap("tab20")
    for k, col in enumerate(["raw units", "after z-score"]):
        left = 0.0
        for i, (f, v) in enumerate(sh[col].items()):
            ax.barh(k, v * 100, left=left, color=cmap(i), edgecolor="white", lw=0.5)
            if v > 0.045:
                ax.text(left + v * 50, k, f"{str(f).replace('_', chr(10))}\n{v*100:.0f}%", ha="center", va="center", fontsize=6.3, color="black")
            left += v * 100
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["raw units", "after z-score"])
    ax.set_xticks([])
    ax.set_title("Share of the squared distance carried by each feature")
    save(fig, "M30_distance_share")


def m31() -> None:
    v = df["lifetime_value"].dropna()
    z = (v - v.mean()) / v.std()
    sl = np.sign(v) * np.log1p(v.abs())
    zl = (sl - sl.mean()) / sl.std()
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 2.8))
    for a, x, t in zip(axs, (v, z, zl), ("raw (euros)", "z-score", "signed log, then z-score")):
        a.hist(x, bins=60, color=BLUE)
        a.set_yticks([])
        a.set_title(t)
    fig.tight_layout()
    save(fig, "M31_scaling_skew")


def m32() -> None:
    Zall: pd.DataFrame = ns["Zall"]
    rng = np.random.default_rng(1)
    q = rng.choice(len(Zall), 200, replace=False)

    def spread(block: np.ndarray) -> float:
        out = []
        for i in q:
            d = np.linalg.norm(block - block[i], axis=1)
            d = d[d > 0]
            out.append(d.std() / d.mean())
        return float(np.median(out))

    ns_ = [2, 4, 8, 14, 23]
    real = [spread(Zall.iloc[:, :n].to_numpy()) for n in ns_]
    base = Zall.iloc[:, :2].to_numpy()
    noise = [spread(np.hstack([base, rng.normal(size=(len(base), n - 2))])) if n > 2 else spread(base) for n in ns_]
    print("M32", np.round(real, 2), np.round(noise, 2))
    fig, ax = plt.subplots(figsize=(6, 3.4))
    ax.plot(ns_, real, "-o", color=BLUE)
    ax.plot(ns_, noise, "-o", color=ORANGE)
    ax.text(23.6, real[-1], "first n real variables", color=BLUE, fontsize=8.5, va="center")
    ax.text(23.6, noise[-1], "2 real + pure noise columns", color=ORANGE, fontsize=8.5, va="center")
    ax.set_xlim(1, 38)
    ax.set_xticks(ns_)
    ax.set_xlabel("number of variables")
    ax.set_ylabel("spread of distances (std / mean)")
    ax.set_ylim(0, 0.75)
    save(fig, "M32_curse")


# ---------------------------------------------------------------- chapter 13
def m33() -> None:
    fig, axs = plt.subplots(1, 2, figsize=(10, 4))
    d = df
    axs[0].scatter(d["knn_score"], d["iso_score"], s=2, alpha=0.2, color=GREY)
    for mask, col, s in [(d["out_knn"] & ~d["out_iso"], BLUE, 8), (d["out_iso"] & ~d["out_knn"], ORANGE, 8), (d["out_both"], RED, 14)]:
        axs[0].scatter(d.loc[mask, "knn_score"], d.loc[mask, "iso_score"], s=s, color=col)
    axs[0].axvline(d["knn_score"].quantile(0.99), color="black", lw=0.7, ls="--")
    axs[0].axhline(d["iso_score"].quantile(0.99), color="black", lw=0.7, ls="--")
    axs[0].set_xlabel("k-NN score")
    axs[0].set_ylabel("Isolation Forest score")
    axs[0].set_title("blue: k-NN only, orange: forest only, red: both (24)")
    xy = ns["pc"].transform(ns["Zd"])
    for t in tiers:
        m = (d["plan_tier_clean"] == t).values
        axs[1].scatter(xy[m, 0], xy[m, 1], s=2, alpha=0.35, color=TIER_COL[t])
    axs[1].set_xlabel("PC1")
    axs[1].set_ylabel("PC2")
    axs[1].set_title("PCA map coloured by tier")
    for i, t in enumerate(tiers):
        axs[1].text(0.99, 0.98 - 0.07 * i, t, transform=axs[1].transAxes, color=TIER_COL[t], ha="right", va="top", fontsize=8.5)
    fig.tight_layout()
    save(fig, "M33_outlier_scores")


def m34() -> None:
    d = df
    top = d["lifetime_value"] >= d["lifetime_value"].quantile(0.99)
    flag = d[["dates_inconsistent", "visits_extreme", "visits_repaired"]].any(axis=1)
    vals = {"data-quality flag": (flag[d["out_any"]].mean() * 100, flag[~d["out_any"]].mean() * 100), "top 1% of value": (top[d["out_any"]].mean() * 100, top[~d["out_any"]].mean() * 100)}
    fig, ax = plt.subplots(figsize=(5.6, 3))
    x = np.arange(2)
    w = 0.36
    ax.bar(x - w / 2, [v[0] for v in vals.values()], w, color=ORANGE)
    ax.bar(x + w / 2, [v[1] for v in vals.values()], w, color=BLUE)
    for xi, v in zip(x, vals.values()):
        ax.text(xi - w / 2, v[0], f"{v[0]:.1f}", ha="center", va="bottom", fontsize=9)
        ax.text(xi + w / 2, v[1], f"{v[1]:.1f}", ha="center", va="bottom", fontsize=9)
    ax.set_xticks(x)
    ax.set_xticklabels(list(vals))
    ax.set_yticks([])
    ax.set_ylim(0, 25)
    ax.set_title("% of members: flagged (orange, 280) vs not flagged (blue)")
    save(fig, "M34_flagged")


# ---------------------------------------------------------------- chapter 14
def m35() -> None:
    g: dict[str, pd.Series] = ns["groups"]
    names = list(g)
    M = pd.concat(g.values(), axis=1).to_numpy().astype(bool)
    keys = pd.Series([tuple(r) for r in M]).value_counts()
    keys = keys[[k != (False,) * 5 for k in keys.index]].head(12)
    none = int((~M.any(axis=1)).sum())
    fig = plt.figure(figsize=(9, 4.2))
    ax = fig.add_axes([0.2, 0.42, 0.78, 0.5])
    ax2 = fig.add_axes([0.2, 0.05, 0.78, 0.33], sharex=ax)
    x = np.arange(len(keys))
    ax.bar(x, keys.values, color=BLUE)
    for xi, v in zip(x, keys.values):
        ax.text(xi, v, f"{v:,}", ha="center", va="bottom", fontsize=7.5)
    ax.set_yticks([])
    ax.set_title(f"Members by combination of rules (meeting no rule: {none:,}, {none/len(M)*100:.0f}%)")
    plt.setp(ax.get_xticklabels(), visible=False)
    ax.tick_params(bottom=False)
    for xi, k in enumerate(keys.index):
        on = [i for i, b in enumerate(k) if b]
        for i in range(5):
            ax2.scatter(xi, i, s=40, color=BLUE if i in on else "#E3E8EF")
        if len(on) > 1:
            ax2.plot([xi, xi], [min(on), max(on)], color=BLUE, lw=2)
    ax2.set_yticks(range(5))
    ax2.set_yticklabels([n.split(" ")[0] for n in names])
    ax2.set_ylim(4.6, -0.6)
    ax2.set_xticks([])
    ax2.tick_params(length=0)
    save(fig, "M35_upset")


def m36() -> None:
    g: dict[str, pd.Series] = ns["groups"]
    names = list(g)
    fig, axs = plt.subplots(2, 3, figsize=(11, 6.2))
    a = axs[0, 0]
    d = df.dropna(subset=["lifetime_value"])
    d = d[d["lifetime_value"] > 0]
    d = d.dropna(subset=["tenure_days"])
    a.hexbin(d["tenure_days"], d["lifetime_value"], gridsize=30, yscale="log", bins="log", cmap="Blues", mincnt=1)
    thr = df["lifetime_value"].quantile(0.75)
    a.axvline(365, color=RED, lw=1)
    a.axhline(thr, color=RED, lw=1)
    a.text(380, 3e6, "H1 = top right region", color=RED, ha="left", fontsize=8)
    a.set_xlabel("tenure_days")
    a.set_ylabel("lifetime_value")
    a.set_title("H1")
    a = axs[0, 1]
    pa = df[df["is_active"] & df["plan_tier_clean"].isin(["dedicated_desk", "full_time"])]
    inbox = pa["utilization_ratio"] < 0.2
    a.scatter(pa.loc[~inbox, "recency_days"], pa.loc[~inbox, "utilization_ratio"], s=4, alpha=0.4, color=GREY)
    a.scatter(pa.loc[inbox, "recency_days"], pa.loc[inbox, "utilization_ratio"], s=4, alpha=0.5, color=ORANGE)
    a.axhline(0.2, color="black", lw=0.7, ls="--")
    a.set_xlabel("recency_days")
    a.set_ylabel("utilization_ratio")
    a.set_title("H2: active premium (orange = below 0.2)")
    a = axs[0, 2]
    rng = np.random.default_rng(0)
    for i, nm in enumerate([names[0], names[2]]):
        v = df.loc[g[nm], "tenure_days"].dropna()
        a.scatter(v, i + rng.uniform(-0.3, 0.3, len(v)), s=2, alpha=0.4, color=[BLUE, TEAL][i])
        a.scatter([v.median()], [i], color="black", s=30, zorder=3)
        a.text(v.median(), i - 0.45, f"median {v.median():.0f}", ha="center", fontsize=8)
    a.set_yticks([0, 1])
    a.set_ylim(-0.7, 1.5)
    a.set_yticklabels(["H1", "H3"])
    a.set_xlabel("tenure_days")
    a.set_title("H3 vs H1")
    a = axs[1, 0]
    sub = df[df["plan_tier_clean"].isin(["hot_desk", "flex"]) & ~df["is_active"]]
    a.hist(sub["tenure_days"].dropna(), bins=np.arange(0, 1100, 20), color=BLUE)
    a.axvline(180, color="black", ls="--", lw=0.8)
    a.set_yticks([])
    a.set_xlabel("tenure_days")
    a.set_title("H4: ended hot_desk and flex")
    a = axs[1, 1]
    med = df.groupby("addon_breadth")["lifetime_value"].median()
    a.bar(med.index, med.values, color=ORANGE)
    a.set_xlabel("addon_breadth")
    a.set_ylabel("median lifetime_value")
    a.set_title("H5")
    a.set_xticks(med.index)
    axs[1, 2].axis("off")
    fig.tight_layout()
    save(fig, "M36_hypotheses")


# ---------------------------------------------------------------- chapter 16
def m37() -> None:
    wrong_tenure = int(df["tenure_days"].isna().sum())
    true_missing = int((df["membership_end"] < df["membership_start"]).sum())
    print("M37 tenure missing", wrong_tenure, "truly end<start", true_missing)
    d2 = df.copy()
    d2["tenure_days"] = (d2["membership_end"].fillna(snap) - d2["membership_start"]).dt.days.where(d2["membership_end"].fillna(snap) >= d2["membership_start"])
    miss_any = d2[ns["metric_features"]].isna().any(axis=1).mean() * 100
    outs = {}
    for c in ns["metric_features"]:
        s = df[c]
        q1, q3 = s.quantile([0.25, 0.75])
        i = q3 - q1
        outs[c] = (s < q1 - 1.5 * i) | (s > q3 + 1.5 * i)
    out_any = pd.concat(outs, axis=1).any(axis=1).mean() * 100
    print("M37 out_any", out_any, "miss_any", miss_any)
    fig, axs = plt.subplots(1, 2, figsize=(8.5, 2.9))
    axs[0].bar(["in the notebook", "should be"], [wrong_tenure, true_missing], color=[ORANGE, BLUE], width=0.5)
    bar_labels(axs[0], "{:,.0f}", False)
    axs[0].set_yticks([])
    axs[0].set_title("Open point 1: no tenure_days")
    axs[1].bar(["printed", "outside fences", "any metric\nmissing"], [63, out_any, miss_any], color=[ORANGE, BLUE, GREY], width=0.5)
    bar_labels(axs[1], "{:.1f}%", False)
    axs[1].set_yticks([])
    axs[1].set_title("Open point 12: what the 63% mixes")
    axs[1].tick_params(axis="x", labelsize=8)
    fig.tight_layout()
    save(fig, "M37_open_points")


if __name__ == "__main__":
    for fn in [m01, m02, m03, m04, m05, m06, m07, m08, m09, m10, m11, m43, m12, m13, m14, m15, m38, m39, m40, m41, m16, m16b, m17, m18, m18b, m19, m20, m21, m22, m42, m23, m24, m25, m26, m27, m28, m29, m30, m31, m32, m33, m34, m35, m36, m37]:
        try:
            fn()
        except Exception as e:  # keep going, report
            import traceback
            traceback.print_exc()
            print("FAILED", fn.__name__, e)
