"""Builds the data file of the two interactive pages (bonus 4 and 6).

Run notebooks 01, 02 and 03 first, then:
    uv run python scripts/build_site.py
It writes interactive/data.json. The clustering steps are the same as in the notebooks.
"""

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
SEED: int = 42

PERSPECTIVES: dict[str, list[str]] = {
    "value": ["lifetime_value", "value_per_visit", "plan_tier", "n_renewals"],
    "behaviour": [
        "avg_weekly_visits",
        "recency_days",
        "utilization_ratio",
        "meeting_room_hours",
        "event_space_hours",
        "guest_passes_issued",
        "addon_breadth",
    ],
}


def fit_kmeans(data: pd.DataFrame, k: int) -> KMeans:
    """K-means with the same settings as in the notebooks."""
    return KMeans(n_clusters=k, init="k-means++", n_init=10, random_state=SEED).fit(
        data
    )


def scale(data: pd.DataFrame) -> pd.DataFrame:
    """Standard scaling that keeps the names."""
    return pd.DataFrame(
        StandardScaler().fit_transform(data), columns=data.columns, index=data.index
    )


def projection(data: pd.DataFrame) -> dict[str, Any]:
    """The first three principal components and the share of variance they keep."""
    pca = PCA(n_components=3, random_state=SEED)
    points = pca.fit_transform(data)
    return {
        "points": np.round(points.T, 3).tolist(),
        "share": np.round(100 * pca.explained_variance_ratio_, 1).tolist(),
    }


def tandem_tree(data: pd.DataFrame, members: pd.Index) -> dict[str, Any]:
    """K-means makes 20 small groups and Ward joins them, as in notebook 02."""
    model = fit_kmeans(data, 20)
    leaf = pd.Series(model.labels_, index=data.index).loc[members]
    return {
        "linkage": np.round(linkage(model.cluster_centers_, method="ward"), 4).tolist(),
        "names": [f"group {number + 1}" for number in range(20)],
        "leaf": leaf.tolist(),
    }


def cell_tree(data: pd.DataFrame, labels: pd.DataFrame) -> dict[str, Any]:
    """Ward on the centres of the value and behaviour combinations, as in notebook 03."""
    key = labels.astype(int).astype(str).agg("-".join, axis=1)
    centres = data.groupby(key).mean()
    position = {name: number for number, name in enumerate(centres.index)}
    return {
        "linkage": np.round(linkage(centres, method="ward"), 4).tolist(),
        "names": [
            f"V{name.split('-')[0]} B{name.split('-')[1]}" for name in centres.index
        ],
        "leaf": key.map(position).tolist(),
    }


def read(name: str) -> pd.DataFrame:
    """One of the tables that the notebooks save."""
    return pd.read_csv(ROOT / "data" / f"{name}.csv", index_col="member_id")


def build() -> dict[str, Any]:
    """Everything the two pages need. Gender, country and industry are left out on purpose."""
    model = read("d2_model")
    members = read("d2_prep")
    profile = read("d2_profile")
    segments = read("d2_segments")["segment"]
    labels = read("d2_labels")
    ids = labels.index

    value_data = scale(model.loc[ids, PERSPECTIVES["value"]])
    behaviour_all = model[PERSPECTIVES["behaviour"]]
    columns = [column for names in PERSPECTIVES.values() for column in names]
    merge_data = scale(model.loc[ids, columns])

    return {
        "ids": ids.tolist(),
        "columns": columns,
        "values": {
            column: members.loc[ids, column].round(2).tolist() for column in columns
        },
        "segment": segments.loc[ids].astype(int).tolist(),
        "value": labels["value"].astype(int).tolist(),
        "behaviour": labels["behaviour"].astype(int).tolist(),
        "active": profile.loc[ids, "is_active"].astype(int).tolist(),
        "views": {
            "all": projection(merge_data),
            "value": projection(value_data),
            "behaviour": projection(behaviour_all.loc[ids]),
        },
        "trees": {
            "value": tandem_tree(value_data, ids),
            "behaviour": tandem_tree(behaviour_all, ids),
            "merged": cell_tree(merge_data, labels),
        },
    }


def main() -> None:
    """Writes interactive/data.json."""
    data = build()
    target = ROOT / "interactive" / "data.json"
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False))
    print(
        "members:",
        len(data["ids"]),
        "| size:",
        round(target.stat().st_size / 1e6, 1),
        "MB",
    )
    for name, view in data["views"].items():
        print(name, "3 components keep", round(sum(view["share"]), 1), "%")


if __name__ == "__main__":
    main()
