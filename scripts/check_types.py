"""Type-check the notebook, the dashboard and the scripts with mypy.

Usage (from the project folder):
    uv run python scripts/check_types.py                         # checks notebooks/Group37_EDA_Code.ipynb too
    uv run python scripts/check_types.py notebooks/Other.ipynb   # another notebook

The notebook's code cells are joined into one temporary module, mypy runs on it, and every error is reported with
the notebook cell it comes from (code cell number, line inside the cell), not with a line of the temporary file.
Settings are in [tool.mypy] in pyproject.toml. Exit code 0 means no type errors.
"""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEADER = "from IPython.display import display   # Jupyter provides display(); the checker needs the import\n"


def notebook_module(path: Path) -> tuple[str, list[tuple[int, int, int]]]:
    """Join the code cells; return the source and, per cell, (first line in the module, code cell number, notebook cell index)."""
    cells = json.loads(path.read_text())["cells"]
    lines, spans = HEADER.splitlines(), []
    number = 0
    for index, cell in enumerate(cells):
        if cell["cell_type"] != "code" or not "".join(cell["source"]).strip():
            continue
        number += 1
        lines.append(f"# ---- code cell {number}")
        spans.append((len(lines) + 1, number, index))
        lines += "".join(cell["source"]).splitlines()
    return "\n".join(lines) + "\n", spans


def locate(line: int, spans: list[tuple[int, int, int]]) -> str:
    start, number, _ = max((s for s in spans if s[0] <= line), default=(1, 0, 0))
    return f"code cell {number}, line {line - start + 1}"


def main() -> int:
    notebooks = [ROOT / a for a in sys.argv[1:]] or [
        ROOT / "notebooks" / "Group37_EDA_Code.ipynb",
        ROOT / "notebooks" / "Group37_EDA_Bonus.ipynb",
    ]
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        targets = [
            str(p)
            for p in (
                ROOT / "dashboard" / "app.py",
                *sorted((ROOT / "scripts").glob("*.py")),
            )
            if p.exists()
        ]
        spans_by_file = {}
        for nb in notebooks:
            module = Path(tmp) / (nb.stem.replace("-", "_") + "_code.py")
            source, spans = notebook_module(nb)
            module.write_text(source)
            spans_by_file[module.name] = (nb.name, spans)
            targets.append(str(module))
        run = subprocess.run(
            [
                sys.executable,
                "-m",
                "mypy",
                "--config-file",
                str(ROOT / "pyproject.toml"),
                "--python-executable",
                sys.executable,
                "--no-error-summary",
                "--show-column-numbers",
                *targets,
            ],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
        for raw in run.stdout.splitlines():
            m = re.match(r"(.+?\.py):(\d+):(?:\d+:)? (error|note|warning): (.*)", raw)
            if not m:
                continue
            file, line, kind, message = Path(m[1]).name, int(m[2]), m[3], m[4]
            if file in spans_by_file:
                name, spans = spans_by_file[file]
                print(f"{name}: {locate(line, spans)}: {kind}: {message}")
            else:
                print(f"{m[1]}:{line}: {kind}: {message}")
            failed += kind == "error"
        if run.returncode not in (0, 1):
            print(run.stderr or run.stdout)
            return run.returncode
    print(f"\n{failed} type error(s)." if failed else "No type errors.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
