"""ACDC member explorer: interactive dashboard (Deliverable 1 bonus, option 3).

Run from the project folder:   uv run streamlit run dashboard/app.py

It reads data/acdc_members_analysis_ready.csv, which the last cell of notebooks/Group37_EDA_Code.ipynb writes.
Unknown values stay empty in that table; every statistic here leaves them out and the page says how many.
"""

from collections.abc import Mapping
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit.delta_generator import DeltaGenerator

DATA = (
    Path(__file__).resolve().parent.parent / "data" / "acdc_members_analysis_ready.csv"
)
TIERS = ["hot_desk", "flex", "dedicated_desk", "full_time", "private_office"]
MIN_CELL = (
    20  # heat-map cells with fewer members are hidden, their averages would be noise
)

NUMERIC = {
    "lifetime_value": "Lifetime value",
    "utilization_ratio": "Utilization (actual / entitled visits)",
    "tenure_days": "Tenure (days)",
    "recency_days": "Recency (days since last swipe)",
    "avg_weekly_visits": "Average weekly visits",
    "total_visits": "Total visits",
    "addon_breadth": "Add-on breadth (services used)",
    "n_renewals": "Renewals",
    "age": "Age",
    "value_per_visit": "Value per visit",
    "rfm_score": "RFM score",
    "meeting_room_hours": "Meeting-room hours",
    "guest_passes_issued": "Guest passes issued",
}
CATEGORIES = {
    "plan_tier": "Plan tier",
    "status": "Status (active / ended)",
    "country": "Country",
    "industry": "Industry",
    "account": "Account type",
    "gender": "Gender",
}
METRICS = {  # label -> (column, function)
    "Median utilization": ("utilization_ratio", "median"),
    "Median lifetime value": ("lifetime_value", "median"),
    "Share still active": ("is_active", "mean"),
    "Median tenure (days)": ("tenure_days", "median"),
    "Median weekly visits": ("avg_weekly_visits", "median"),
    "Mean add-on breadth": ("addon_breadth", "mean"),
    "Share paying but absent": ("paying_but_absent", "mean"),
}

WITH_NONE = {
    "(none)": "(none)",
    **CATEGORIES,
}  # "no split / no color" plus the categories

st.set_page_config(page_title="ACDC member explorer", layout="wide")


@st.cache_data
def load() -> pd.DataFrame | None:
    if not DATA.exists():
        return None
    df = pd.read_csv(DATA, parse_dates=["membership_start", "membership_end"])
    df["status"] = np.where(df["is_active"], "active", "ended")
    df["account"] = np.where(df["is_team_account"], "team", "individual")
    df["plan_tier"] = df["plan_tier_clean"].fillna("unknown").astype(str)
    df["country"], df["industry"], df["gender"] = (
        df["country_clean"],
        df["industry_clean"],
        df["gender_clean"],
    )
    return df


def pick(
    where: DeltaGenerator,
    label: str,
    options: Mapping[str, str],
    key: str,
    index: int = 0,
) -> str:
    """A select box over the keys of `options`, shown with their labels. Always returns one of the keys."""
    keys = list(options)
    choice = where.selectbox(
        label, keys, index=index, format_func=lambda k: options[k], key=key
    )
    return choice if choice is not None else keys[index]


def unknown_note(frame: pd.DataFrame, column: str) -> str:
    n = int(frame[column].isna().sum())
    return (
        f"{n:,} members have an unknown value and are left out."
        if n
        else "No unknown values."
    )


df = load()
st.title("ACDC member explorer")
if df is None:
    st.error(
        f"Data file not found: {DATA}. Run notebooks/Group37_EDA_Code.ipynb to create it."
    )
    st.stop()

# ---------------------------------------------------------------- sidebar filters
st.sidebar.header("Filters")
tiers = st.sidebar.multiselect(
    "Plan tier", TIERS + ["unknown"], default=TIERS + ["unknown"]
)
status = st.sidebar.radio("Status", ["all", "active", "ended"], horizontal=True)
account = st.sidebar.multiselect(
    "Account type", ["individual", "team"], default=["individual", "team"]
)
with st.sidebar.expander("Country and industry"):
    countries = st.multiselect(
        "Country",
        sorted(df["country"].unique()),
        default=sorted(df["country"].unique()),
    )
    industries = st.multiselect(
        "Industry",
        sorted(df["industry"].unique()),
        default=sorted(df["industry"].unique()),
    )
age_lo, age_hi = int(df["age"].min()), int(df["age"].max())
age = st.sidebar.slider("Age", age_lo, age_hi, (age_lo, age_hi))
ten_hi = int(df["tenure_days"].max())
tenure = st.sidebar.slider("Tenure (days)", 0, ten_hi, (0, ten_hi))
keep_unknown = st.sidebar.checkbox(
    "Keep members with unknown age or tenure", value=True
)
ltv_known = st.sidebar.checkbox("Known lifetime value only", value=False)

mask = (
    df["plan_tier"].isin(tiers)
    & df["account"].isin(account)
    & df["country"].isin(countries)
    & df["industry"].isin(industries)
)
if status != "all":
    mask &= df["status"] == status
mask &= df["age"].between(*age) | (df["age"].isna() & keep_unknown)
mask &= df["tenure_days"].between(*tenure) | (df["tenure_days"].isna() & keep_unknown)
if ltv_known:
    mask &= df["lifetime_value"].notna()
view = df[mask]
if view.empty:
    st.warning("No members match these filters.")
    st.stop()

# ---------------------------------------------------------------- key figures
c = st.columns(5)
c[0].metric("Members", f"{len(view):,}", f"{len(view) / len(df):.0%} of all")
c[1].metric("Still active", f"{view['is_active'].mean():.0%}")
c[2].metric(
    "Median lifetime value",
    f"{view['lifetime_value'].median():,.0f}"
    if view["lifetime_value"].notna().any()
    else "n/a",
)
c[3].metric(
    "Median utilization",
    f"{view['utilization_ratio'].median():.2f}"
    if view["utilization_ratio"].notna().any()
    else "n/a",
)
c[4].metric(
    "Paying but absent",
    f"{int(view['paying_but_absent'].sum()):,}",
    help="Active dedicated_desk and full_time members who use less than a fifth of their plan.",
)

tab_dist, tab_cmp, tab_rel, tab_members = st.tabs(
    ["Distributions", "Compare", "Relationships", "Members"]
)

# ---------------------------------------------------------------- distributions
with tab_dist:
    left, mid, right, last, clip_col = st.columns([2, 2, 1.5, 2, 2])
    var = pick(left, "Variable", NUMERIC, "dist_var")
    split = pick(mid, "Split by", WITH_NONE, "dist_split")
    kind = right.radio(
        "Chart", ["Histogram", "Box plot"], horizontal=True, key="dist_kind"
    )
    log = last.checkbox("Log scale (positive values only)", key="dist_log")
    clip = clip_col.checkbox(
        "Hide the top 1% (for display)",
        value=True,
        key="dist_clip",
        help="A few extreme values (lifetime value reaches 3.4 million) would squash everything else into one bar.",
    )
    data = view[view[var].notna()]
    if log:
        data = data[data[var] > 0]
    if clip and not data.empty:
        data = data[data[var] <= data[var].quantile(0.99)]
    color = None if split == "(none)" else split
    if data.empty:
        st.info("No known values for this variable in the current selection.")
    else:
        if kind == "Histogram":
            fig = px.histogram(
                data,
                x=var,
                color=color,
                nbins=40,
                barmode="overlay",
                opacity=0.7,
                log_x=log,
                category_orders={"plan_tier": TIERS},
                labels={var: NUMERIC[var]},
            )
        else:
            fig = px.box(
                data,
                y=var,
                x=color,
                color=color,
                log_y=log,
                category_orders={"plan_tier": TIERS},
                labels={var: NUMERIC[var]},
            )
        st.plotly_chart(fig, width="stretch", key="dist_chart")
    st.caption(
        unknown_note(view, var)
        + (" Log scale shows positive values only." if log else "")
        + (" The top 1% of values is hidden." if clip else "")
    )

# ---------------------------------------------------------------- compare (heat map)
with tab_cmp:
    a, b, m = st.columns(3)
    row = pick(a, "Rows", CATEGORIES, "cmp_row", index=0)
    col = pick(b, "Columns", CATEGORIES, "cmp_col", index=1)
    metric = pick(m, "Metric", {name: name for name in METRICS}, "cmp_metric")
    column, func = METRICS[metric]
    if row == col:
        st.error(
            "Rows and columns cannot be the same category. Pick two different ones."
        )
    else:
        grid = (
            view.groupby([row, col], observed=True)[column]
            .agg([func, "count"])
            .reset_index()
        )
        values = grid.pivot(index=row, columns=col, values=func)
        counts = (
            grid.pivot(index=row, columns=col, values="count").fillna(0).astype(int)
        )
        values = values.where(counts >= MIN_CELL)
        if row == "plan_tier":
            values, counts = (
                values.reindex([t for t in TIERS + ["unknown"] if t in values.index]),
                counts.reindex([t for t in TIERS + ["unknown"] if t in counts.index]),
            )
        if values.notna().to_numpy().any():
            st.plotly_chart(
                px.imshow(
                    values,
                    text_auto=".2f",
                    aspect="auto",
                    color_continuous_scale="Blues",
                    labels={"color": metric},
                ),
                width="stretch",
                key="cmp_chart",
            )
        else:
            st.info(
                f"Every cell has fewer than {MIN_CELL} members. Widen the filters or pick coarser categories."
            )
        st.caption(
            f"Cells with fewer than {MIN_CELL} members are hidden. Members per cell:"
        )
        st.dataframe(counts, width="stretch")

# ---------------------------------------------------------------- relationships
with tab_rel:
    a, b, c3, d = st.columns(4)
    x = pick(a, "X", NUMERIC, "rel_x", index=2)
    y = pick(b, "Y", NUMERIC, "rel_y", index=1)
    hue = pick(c3, "Color by", WITH_NONE, "rel_color", index=2)
    log_xy = d.checkbox("Log axes (positive values only)", key="rel_log")
    if x == y:
        st.error(
            "The X and Y axes cannot be the same variable. Pick two different variables."
        )
    else:
        pair = view[[x, y] + ([] if hue == "(none)" else [hue])].dropna()
        if log_xy:
            pair = pair[(pair[x] > 0) & (pair[y] > 0)]
        if len(pair) < 3:
            st.info("Not enough members with both values known.")
        else:
            shown = pair.sample(min(len(pair), 4000), random_state=0)
            fig = px.scatter(
                shown,
                x=x,
                y=y,
                color=None if hue == "(none)" else hue,
                opacity=0.5,
                log_x=log_xy,
                log_y=log_xy,
                render_mode="svg",
                category_orders={"plan_tier": TIERS},
                labels={x: NUMERIC[x], y: NUMERIC[y]},
            )
            st.plotly_chart(fig, width="stretch", key="rel_chart")
            rho = pair[x].rank().corr(pair[y].rank())
            st.caption(
                f"Rank correlation {rho:.2f} on {len(pair):,} members with both values known (at most 4,000 points drawn). "
                f"{len(view) - len(pair):,} members in the selection are left out."
            )

# ---------------------------------------------------------------- members (drill-down)
with tab_members:
    drill = pick(st.container(), "Drill down by", CATEGORIES, "drill_by")
    counts = view[drill].value_counts().rename_axis(drill).reset_index(name="members")
    if drill == "plan_tier":
        counts[drill] = pd.Categorical(counts[drill], TIERS + ["unknown"], ordered=True)
        counts = counts.sort_values(drill)
    event = st.plotly_chart(
        px.bar(counts, x=drill, y="members", text="members"),
        width="stretch",
        key="drill_chart",
        on_select="rerun",
        selection_mode=("points",),
    )
    picked = {
        str(p.get("x"))
        for p in (event.selection.points if event and event.selection else [])
    }
    table = view[view[drill].astype(str).isin(picked)] if picked else view
    st.write(
        f"**{len(table):,} members**"
        + (
            f" in {', '.join(sorted(picked))}"
            if picked
            else " (select bars above to narrow the list)"
        )
    )
    cols = [
        "member_id",
        "plan_tier",
        "status",
        "country",
        "industry",
        "account",
        "age",
        "tenure_days",
        "recency_days",
        "utilization_ratio",
        "avg_weekly_visits",
        "addon_breadth",
        "n_renewals",
        "lifetime_value",
        "paying_but_absent",
    ]
    st.dataframe(
        table[cols].sort_values("lifetime_value", ascending=False),
        width="stretch",
        hide_index=True,
    )
    st.download_button(
        "Download these members as CSV",
        table.drop(
            columns=["status", "account", "plan_tier", "country", "industry", "gender"]
        ).to_csv(index=False),
        file_name="acdc_selected_members.csv",
        mime="text/csv",
    )
