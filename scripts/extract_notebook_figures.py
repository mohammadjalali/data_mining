"""Save the charts that the EDA notebook draws as PNG files for the report (eda_report/figures/).

Usage (from the project folder, after running the notebook so that its cells have outputs):
    uv run python scripts/extract_notebook_figures.py
A chart is found by the first words of the code cell that draws it, so adding or moving cells does not break the file names.
"""

import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTEBOOK = ROOT / "notebooks" / "Group01_EDA_Code.ipynb"
OUT = ROOT / "eda_report" / "figures"

# first words of the drawing cell -> file name
CHARTS: dict[str, str] = {
    '# What "spellings collide"': "spellings.png",
    "from matplotlib.axes import Axes": "profile_cards.png",
    "# 6. Dates.": "date_formats.png",
    "# The overview: every issue": "register.png",
    "import matplotlib.dates as mdates": "explore_dates.png",
    "# Ages: where is the plausible block": "explore_ages.png",
    "# Visit frequency: is": "explore_visits.png",
    "# How we found the 999": "found_999.png",
    '# Q1: does "no end date"': "q1_last_swipe.png",
    "# Q2/Q3: does days_since_last_visit": "q2_recency_agreement.png",
    "# Q4: why do so many members": "q4_start_month.png",
    "# Q: how many values are impossible": "value_rules_and_outliers.png",
    "# Q: does entitlement line up": "entitled_vs_actual.png",
    "# Q: is the missing data random": "missing_data.png",
    "# Who are the members?": "demographics.png",
    "# Plan tier: how big is each tier": "plan_tier.png",
    "# Engagement: how often members come": "engagement.png",
    "# Add-ons: how many members use each one": "addons.png",
    "# Financial: lifetime value is very skewed": "financial.png",
    "# Do the engineered features show": "engineered_features.png",
    "# Which variables are related": "correlation_and_eta.png",
    "# Independents vs employees in 2023": "eurostat.png",
}


def main() -> None:
    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    found: set[str] = set()
    for cell in notebook["cells"]:
        if cell["cell_type"] != "code":
            continue
        source = "".join(cell["source"])
        name = next(
            (file for start, file in CHARTS.items() if source.startswith(start)), None
        )
        images = [
            out["data"]["image/png"]
            for out in cell.get("outputs", [])
            if "image/png" in out.get("data", {})
        ]
        if name and images:
            (OUT / name).write_bytes(base64.b64decode(images[0]))
            found.add(name)
    missing = sorted(set(CHARTS.values()) - found)
    print(f"Wrote {len(found)} charts to {OUT.relative_to(ROOT)}")
    if missing:
        print("No output found for (run the notebook first):", ", ".join(missing))


if __name__ == "__main__":
    main()
