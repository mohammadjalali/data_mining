"""Run the code cells of the Group 37 notebook (read only) and return its namespace.

The notebook is not edited. Plots are switched off and the export cell (72) is never run.
Snapshots: ns['df_pre'] is the repaired table before the duplicates are dropped (15,465 rows).
"""
from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
NB = ROOT / "notebooks" / "Group37_EDA_Code.ipynb"


def run(last_cell: int = 69) -> dict[str, Any]:
    nb = json.loads(NB.read_text())
    ns: dict[str, Any] = {"display": lambda *a, **k: None}
    old = os.getcwd()
    os.chdir(ROOT / "notebooks")
    show = plt.show
    plt.show = lambda *a, **k: None  # type: ignore[assignment]
    try:
        for i, c in enumerate(nb["cells"]):
            if i > last_cell:
                break
            if c["cell_type"] != "code":
                continue
            if i == 23:
                ns['df_rawparsed'] = ns['df'].copy()
            if i == 31 or (i == 32 and "df_pre" not in ns):
                ns["df_pre"] = ns["df"].copy()
                ns["rules_pre"] = dict(ns["rules"])
            src = "".join(c["source"])
            with contextlib.redirect_stdout(io.StringIO()) as buf:
                exec(compile(src, f"cell{i}", "exec"), ns)
            ns.setdefault("_out", {})[i] = buf.getvalue()
            plt.close("all")
    finally:
        plt.show = show
        os.chdir(old)
    return ns


if __name__ == "__main__":
    ns = run()
    print(ns["df"].shape, ns["df_pre"].shape)
    for k in (30, 38, 58, 64, 65):
        print(k, ns["_out"][k][:600])
