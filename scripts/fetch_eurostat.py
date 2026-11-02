"""Rebuild data/external_eurostat_remote_work.csv from the Eurostat API (Deliverable 1 bonus, notebook section 6).

Source: Eurostat, EU Labour Force Survey, table lfsa_ehomp ("Employed persons working from home by professional
status, % of total employment"). We keep: both sexes, age 15-64, "usually" working from home, three worker groups,
ACDC's main countries plus the EU-27, 2019-2024. Needs internet access (run `uv sync` first).

Usage (from the project folder):
    uv run python scripts/fetch_eurostat.py                 # writes data/external_eurostat_remote_work.csv
    uv run python scripts/fetch_eurostat.py --out /tmp/x.csv
"""

import argparse
import csv
import json
import ssl
import urllib.request
from datetime import date
from pathlib import Path

BASE = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/lfsa_ehomp"
PARAMS = (
    [
        ("format", "JSON"),
        ("lang", "en"),
        ("sex", "T"),
        ("age", "Y15-64"),
        ("frequenc", "USU"),
    ]
    + [("wstatus", w) for w in ("EMP", "SAL", "SELF_NS")]
    + [("geo", g) for g in ("PT", "DE", "ES", "FR", "NL", "IE", "UK", "EU27_2020")]
    + [("time", str(y)) for y in range(2019, 2025)]
)
GROUPS = {"EMP": "all employed", "SAL": "employees", "SELF_NS": "own-account workers"}
COUNTRIES = {
    "PT": "Portugal",
    "DE": "Germany",
    "ES": "Spain",
    "FR": "France",
    "NL": "Netherlands",
    "IE": "Ireland",
    "UK": "United Kingdom",
    "EU27_2020": "EU-27",
}
SOURCE = (
    "Eurostat, EU Labour Force Survey, table lfsa_ehomp (usually working from home, "
    "% of total employment, age 15-64, both sexes)"
)
URL = "https://ec.europa.eu/eurostat/databrowser/view/lfsa_ehomp/default/table"


def ssl_context() -> ssl.SSLContext:
    """uv's Python does not see the system certificates; certifi (installed with the project) fixes that."""
    try:
        import certifi

        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def fetch() -> dict:
    query = "&".join(f"{k}={v}" for k, v in PARAMS)
    with urllib.request.urlopen(
        f"{BASE}?{query}", timeout=60, context=ssl_context()
    ) as response:
        data = json.load(response)
    if "error" in data:
        raise SystemExit(f"Eurostat API error: {data['error']}")
    return data


def rows(data: dict) -> list[dict]:
    ids, sizes = data["id"], data["size"]
    labels = {}
    for dim in ids:
        index = data["dimension"][dim]["category"]["index"]
        labels[dim] = list(index) if isinstance(index, dict) else index
    flags = data.get("status", {})
    out = []
    for flat, value in data["value"].items():
        position, rest = [], int(flat)
        for size in reversed(sizes):
            position.append(rest % size)
            rest //= size
        cell = {dim: labels[dim][i] for dim, i in zip(ids, reversed(position))}
        out.append(
            {
                "geo": cell["geo"],
                "country": COUNTRIES[cell["geo"]],
                "year": int(cell["time"]),
                "worker_group": GROUPS[cell["wstatus"]],
                "usually_work_from_home_pct": value,
                "eurostat_flag": flags.get(flat, ""),
            }
        )
    return sorted(out, key=lambda r: (r["geo"], r["worker_group"], r["year"]))


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--out",
        default=str(
            Path(__file__).resolve().parent.parent
            / "data"
            / "external_eurostat_remote_work.csv"
        ),
    )
    args = parser.parse_args()
    data = fetch()
    table = rows(data)
    updated = (data.get("updated") or "")[:10]
    columns = [
        "geo",
        "country",
        "year",
        "worker_group",
        "usually_work_from_home_pct",
        "eurostat_flag",
        "source",
        "source_url",
        "dataset_updated",
        "retrieved",
    ]
    with open(args.out, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for row in table:
            writer.writerow(
                {
                    **row,
                    "source": SOURCE,
                    "source_url": URL,
                    "dataset_updated": updated,
                    "retrieved": date.today().isoformat(),
                }
            )
    print(
        f"{len(table)} rows written to {args.out} (Eurostat dataset updated {updated or 'unknown'})"
    )


if __name__ == "__main__":
    main()
