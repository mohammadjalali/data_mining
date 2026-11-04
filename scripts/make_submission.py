"""Build the submission files for a deliverable, with the exact file names the guide requires.

Usage (from the project folder):
    uv run python scripts/make_submission.py d1 --execute   # Deliverable 1: EDA notebook + slides
    uv run python scripts/make_submission.py d2 --execute   # Deliverable 2: clustering notebook + report

The notebooks stored in git have no outputs (see scripts/setup_git.py), but the hand-in must have every cell run with
its output visible. --execute runs the notebooks for you, in this Python environment, and ships the executed copies;
your working files are not changed. Without --execute the notebook must already be run in your working folder.

What it produces in submission/ (this folder is git-ignored):
    Group37_EDA_Code.ipynb, Group37_EDA_Bonus.ipynb, Group37_EDA_Slides.pdf (d1: upload these two files; the bonus notebook goes with them)
    Group37_Clustering_Code.ipynb, Group37_Clustering_Report.pdf (d2: upload these two files)
    Group37_D1_package.zip / Group37_D2_package.zip              (everything needed to re-run the work)

Before it builds anything it checks that the notebook has no error outputs and that every code cell was run,
and it lists placeholders that are still in the files (names, TODO, "Placeholder" in the report).

Options:
    --group 37          group number used in the file names (default 37)
    --allow-missing     build even if the slides / the D2 notebook / the report PDF do not exist yet
    --no-dataset        leave data/acdc_members.csv out of the package (the notebook cannot run without it)
    --execute           run the notebook(s) first and ship the executed copy (start with `uv run python`)
    --force             build even if the notebook has errors or unexecuted cells
    --out DIR           output folder (default submission)
"""

import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# files every package carries so that the work can be re-run
COMMON = [
    "README.md",
    "pyproject.toml",
    "uv.lock",
    ".python-version",
    "scripts/fetch_eurostat.py",
    "scripts/check_types.py",
    "scripts/export_notebook.py",
    "scripts/make_submission.py",
    "scripts/make_slide_figures.py",
]
DATA_ALWAYS = [
    "data/external_eurostat_remote_work.csv",
    "data/acdc_members_analysis_ready.csv",
]
DATASET = "data/acdc_members.csv"
DASHBOARD = ["dashboard/app.py", "dashboard/screenshots"]

NOTEBOOK_PLACEHOLDERS = [
    r"\bMember [ABC]\b",
    r"GroupXX",
    r"\bTODO\b",
    r"student IDs before submitting",
]
REPORT_PLACEHOLDERS = [
    r"Placeholder",
    r"XXXXXXX",
    r"Fill in before submission",
    r"Signatures / names to be added",
    r"Student Name",
]


def size(path: Path) -> str:
    n = path.stat().st_size
    return f"{n / 1_000_000:.1f} MB" if n >= 1_000_000 else f"{max(n // 1000, 1)} KB"


def check_notebook(path: Path, label: str) -> tuple[list[str], list[str]]:
    """Return (blocking problems, warnings) for a notebook."""
    nb = json.loads(path.read_text())
    problems, warnings = [], []
    code = [
        c
        for c in nb["cells"]
        if c["cell_type"] == "code" and "".join(c["source"]).strip()
    ]
    unexecuted = [c for c in code if c.get("execution_count") is None]
    errors = [
        o for c in code for o in c.get("outputs", []) if o.get("output_type") == "error"
    ]
    if unexecuted:
        problems.append(
            f"{label}: {len(unexecuted)} code cell(s) were never run (the guide wants every cell executed with visible outputs); "
            "run all cells in Jupyter, or add --execute"
        )
    if errors:
        problems.append(f"{label}: {len(errors)} cell(s) end in an error")
    text = "\n".join("".join(c["source"]) for c in nb["cells"])
    for pattern in NOTEBOOK_PLACEHOLDERS:
        hits = len(re.findall(pattern, text))
        if hits:
            warnings.append(
                f"{label}: still contains '{pattern.strip(chr(92) + 'b')}' ({hits}x)"
            )
    return problems, warnings


def check_report(report_dir: Path) -> list[str]:
    warnings = []
    for tex in sorted(report_dir.glob("sections/*.tex")):
        text = tex.read_text()
        for pattern in REPORT_PLACEHOLDERS:
            hits = len(re.findall(pattern, text))
            if hits:
                warnings.append(
                    f"report/{tex.relative_to(report_dir)}: still contains '{pattern}' ({hits}x)"
                )
    return warnings


def compile_report(report_dir: Path, target: Path) -> str | None:
    """Compile report/main.tex with pdflatex (two passes). Return an error message, or None on success."""
    if not shutil.which("pdflatex"):
        return "pdflatex not found: install a LaTeX distribution (MacTeX / TeX Live) or compile the report yourself"
    with tempfile.TemporaryDirectory() as tmp:
        for _ in range(2):
            run = subprocess.run(
                [
                    "pdflatex",
                    "-interaction=nonstopmode",
                    "-halt-on-error",
                    f"-output-directory={tmp}",
                    "main.tex",
                ],
                cwd=report_dir,
                capture_output=True,
                text=True,
            )
            if run.returncode != 0:
                lines = [l for l in run.stdout.splitlines() if l.startswith("!")]
                return "LaTeX failed: " + (lines[0] if lines else "see report/main.log")
        shutil.copy(Path(tmp) / "main.pdf", target)
    return None


def execute_notebook(source: Path, target: Path) -> str | None:
    """Run every cell of a notebook with this Python (the project environment) and save the executed copy to target.
    Return an error message, or None on success."""
    if (
        importlib.util.find_spec("nbconvert") is None
        or importlib.util.find_spec("ipykernel") is None
    ):
        return "nbconvert / ipykernel not found: start the script with  uv run python scripts/make_submission.py ..."
    with tempfile.TemporaryDirectory() as tmp:
        kernel_dir = (
            Path(tmp) / "kernels" / "submission"
        )  # a private kernel that is exactly this Python, whatever kernels the user has
        kernel_dir.mkdir(parents=True)
        (kernel_dir / "kernel.json").write_text(
            json.dumps(
                {
                    "argv": [
                        sys.executable,
                        "-m",
                        "ipykernel_launcher",
                        "-f",
                        "{connection_file}",
                    ],
                    "display_name": "Python 3",
                    "language": "python",
                }
            )
        )
        run = subprocess.run(
            [
                sys.executable,
                "-m",
                "nbconvert",
                "--to",
                "notebook",
                "--execute",
                "--ExecutePreprocessor.timeout=1800",
                "--ExecutePreprocessor.kernel_name=submission",
                f"--output-dir={tmp}",
                "--output=executed.ipynb",
                str(source),
            ],
            cwd=source.parent,
            env={**os.environ, "JUPYTER_PATH": tmp},
            capture_output=True,
            text=True,
        )  # cwd: the notebook uses ../data paths
        if run.returncode != 0:
            lines = [line for line in run.stderr.splitlines() if line.strip()]
            return f"running {source.name} failed: " + (
                lines[-1] if lines else "no error message"
            )
        notebook = json.loads((Path(tmp) / "executed.ipynb").read_text())
        notebook["metadata"]["kernelspec"] = {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        }
        target.write_text(json.dumps(notebook, indent=1, ensure_ascii=False) + "\n")
    return None


def expand(paths: list[str], include_dataset: bool) -> list[Path]:
    files = []
    for rel in paths + ([DATASET] if include_dataset else []):
        path = ROOT / rel
        if path.is_dir():
            files += [
                p
                for p in sorted(path.rglob("*"))
                if p.is_file()
                and "__pycache__" not in p.parts
                and not p.name.startswith(".")
            ]
        elif path.is_file():
            files.append(path)
    return files


def write_zip(
    target: Path, folder: str, files: list[Path], replace: dict[Path, Path]
) -> None:
    """Zip the files under one folder; `replace` swaps a file for another (the executed notebook for the one in git)."""
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(set(files)):
            archive.write(
                replace.get(path, path), f"{folder}/{path.relative_to(ROOT).as_posix()}"
            )


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("deliverable", choices=["d1", "d2"])
    parser.add_argument("--group", default="37")
    parser.add_argument("--allow-missing", action="store_true")
    parser.add_argument("--no-dataset", action="store_true")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--out", default="submission")
    args = parser.parse_args()

    g, d1 = args.group, args.deliverable == "d1"
    out = ROOT / args.out
    notebook_name = (
        f"Group{g}_EDA_Code.ipynb" if d1 else f"Group{g}_Clustering_Code.ipynb"
    )
    notebook = ROOT / "notebooks" / notebook_name
    second_name = (
        f"Group{g}_EDA_Slides.pdf" if d1 else f"Group{g}_Clustering_Report.pdf"
    )
    problems, warnings, missing = [], [], []

    # ---- required files
    out.mkdir(exist_ok=True)
    replace: dict[
        Path, Path
    ] = {}  # notebook in the repo -> the executed copy that is shipped instead
    bonus = ROOT / "notebooks" / f"Group{g}_EDA_Bonus.ipynb"  # runs after the main notebook, which writes its input table
    to_ship = (
        [notebook, bonus]
        if d1
        else [notebook, ROOT / "notebooks" / f"Group{g}_EDA_Code.ipynb"]
    )
    for nb_path in [n for n in to_ship if n.exists()]:
        if args.execute:
            executed_copy = out / f"executed_{nb_path.name}"
            print(f"Running {nb_path.name} ...")
            run_error = execute_notebook(nb_path, executed_copy)
            if run_error:
                print("NOT BUILT:", run_error)
                return 1
            replace[nb_path] = executed_copy
    if notebook.exists():
        p, w = check_notebook(replace.get(notebook, notebook), notebook_name)
        problems += p
        warnings += w
    else:
        missing.append(f"notebooks/{notebook_name}")
    if d1 and bonus.exists():
        p, w = check_notebook(replace.get(bonus, bonus), bonus.name)
        problems += p
        warnings += w
    second_target = out / second_name
    if d1:
        if (
            (ROOT / "slides" / "main.tex").exists()
            and not (ROOT / "slides" / second_name.replace(".pdf", ".pptx")).exists()
            and shutil.which("pdflatex")
        ):  # rebuild the slides from their LaTeX source
            build = subprocess.run(
                ["make", "-C", str(ROOT / "slides")], capture_output=True, text=True
            )
            if build.returncode != 0:
                warnings.append(
                    "the slides did not compile (run `make` in slides/ to see why); using the existing PDF if there is one"
                )
        slides = next(
            (
                c
                for c in (ROOT / "slides" / second_name, ROOT / second_name)
                if c.exists()
            ),
            None,
        )
        if slides:
            shutil.copy(slides, second_target)
        else:
            missing.append(f"slides/{second_name}")
    else:
        warnings += check_report(ROOT / "report")
        error = compile_report(ROOT / "report", second_target)
        if error:
            missing.append(f"{second_name} ({error})")

    if missing and not args.allow_missing:
        problems += [f"missing: {m}" for m in missing]
    else:
        warnings += [f"not built yet, left out: {m}" for m in missing]

    # ---- stop on blocking problems
    if problems and not args.force:
        print("NOT BUILT. Fix these first (or use --allow-missing / --force):")
        for item in problems:
            print("  -", item)
        return 1
    if problems:
        warnings += [f"forced despite: {item}" for item in problems]

    # ---- the files to upload + the package
    produced = []
    if notebook.exists():
        shutil.copy(replace.get(notebook, notebook), out / notebook_name)
        produced.append(out / notebook_name)
    if d1 and bonus.exists():
        shutil.copy(replace.get(bonus, bonus), out / bonus.name)
        produced.append(out / bonus.name)
    if second_target.exists():
        produced.append(second_target)

    support = (
        COMMON
        + DASHBOARD
        + ["docs/EDA_WALKTHROUGH.md"]
        + DATA_ALWAYS
        + [f"notebooks/{notebook_name}"]
    )
    if d1:
        support += ["slides", f"notebooks/{bonus.name}"]
    else:
        support += [
            "report/main.tex",
            "report/Makefile",
            "report/sections",
            "report/figures",
            f"notebooks/Group{g}_EDA_Code.ipynb",
        ]
    files = expand(support, include_dataset=not args.no_dataset)
    if args.no_dataset:
        warnings.append(
            "dataset left out of the package: put data/acdc_members.csv back before running the notebook"
        )
    package = out / f"Group{g}_{args.deliverable.upper()}_package.zip"
    write_zip(package, package.stem, files, replace)
    produced.append(package)

    print(f"Built in {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}/:")
    for path in produced:
        print(f"  {path.name:42s} {size(path)}")
    print(
        f"\nUpload: {notebook_name} and {second_name}"
        + (f" (plus {bonus.name}, the bonus notebook)" if d1 and bonus.exists() else "")
        + (
            ""
            if all(p.exists() for p in (out / notebook_name, second_target))
            else "  (one of them does not exist yet)"
        )
    )
    print(
        f"The package ({package.name}, {len(set(files))} files) holds everything needed to re-run the work."
    )
    for executed_copy in replace.values():
        executed_copy.unlink()  # the temporary executed copies are now inside the zip and the uploaded file
    if warnings:
        print("\nStill to do before you upload:")
        for item in warnings:
            print("  -", item)
    return 0


if __name__ == "__main__":
    sys.exit(main())
